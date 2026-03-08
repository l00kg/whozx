"""RDAP lookup client using bootstrap discovery."""

from __future__ import annotations

import json
from urllib.request import Request, urlopen

from whozx.config import DEFAULT_TIMEOUT_SECONDS, RDAP_BOOTSTRAP_URL
from whozx.models import RDAPReport
from whozx.retry import run_with_retry


class RDAPClient:
    """Resolve RDAP service and fetch normalized RDAP fields."""

    def __init__(self, timeout_seconds: float = DEFAULT_TIMEOUT_SECONDS) -> None:
        self.timeout_seconds = timeout_seconds

    def lookup_domain(
        self,
        domain: str,
        retry_count: int = 0,
        retry_delay_seconds: float = 0.5,
    ) -> RDAPReport:
        """Query RDAP for a registrable domain and normalize output fields."""

        try:
            bootstrap = run_with_retry(
                operation=lambda: self._fetch_json(RDAP_BOOTSTRAP_URL),
                retry_count=retry_count,
                retry_delay_seconds=retry_delay_seconds,
                retry_on=(TimeoutError,),
            )
            service_url = self._find_service_url(bootstrap, domain)
            if not service_url:
                return RDAPReport(error="No RDAP service found for domain TLD.")

            payload = run_with_retry(
                operation=lambda: self._fetch_json(
                    f"{service_url.rstrip('/')}/domain/{domain}"
                ),
                retry_count=retry_count,
                retry_delay_seconds=retry_delay_seconds,
                retry_on=(TimeoutError,),
            )
            return self._map_payload(payload)
        except Exception as exc:
            return RDAPReport(error=str(exc) or exc.__class__.__name__)

    def _fetch_json(self, url: str) -> dict:
        request = Request(url, headers={"User-Agent": "whozx/0.1"})
        with urlopen(request, timeout=self.timeout_seconds) as response:
            body = response.read().decode("utf-8")
        return json.loads(body)

    @staticmethod
    def _find_service_url(bootstrap: dict, domain: str) -> str | None:
        tld = domain.rsplit(".", maxsplit=1)[-1].lower()
        services = bootstrap.get("services", [])
        for item in services:
            if len(item) < 2:
                continue
            suffixes = [suffix.lower().lstrip(".") for suffix in item[0]]
            urls = item[1]
            if tld in suffixes and urls:
                return urls[0]
        return None

    def _map_payload(self, payload: dict) -> RDAPReport:
        events = payload.get("events", [])
        event_dates = {
            entry.get("eventAction", ""): entry.get("eventDate", "") for entry in events
        }

        entities = payload.get("entities", [])
        registrar = self._find_entity_value(
            entities,
            role="registrar",
            fields=("fn", "org"),
        )
        registrant_org = self._find_entity_value(
            entities,
            role="registrant",
            fields=("org", "fn"),
        )
        country = self._find_entity_country(entities, role="registrant")

        nameservers = [
            ns.get("ldhName", "")
            for ns in payload.get("nameservers", [])
            if ns.get("ldhName")
        ]

        created_at = (
            event_dates.get("registration")
            or event_dates.get("created")
            or event_dates.get("last changed")
            or ""
        )
        expires_at = (
            event_dates.get("expiration")
            or event_dates.get("expiry")
            or event_dates.get("deleted")
            or ""
        )

        return RDAPReport(
            registrar=registrar,
            created_at=created_at,
            expires_at=expires_at,
            status=payload.get("status", []),
            nameservers=nameservers,
            registrant_org=registrant_org,
            country=country,
            error="",
        )

    @staticmethod
    def _find_entity_value(
        entities: list[dict],
        role: str,
        fields: tuple[str, ...],
    ) -> str:
        for entity in entities:
            roles = [item.lower() for item in entity.get("roles", [])]
            if role not in roles:
                continue
            vcard = entity.get("vcardArray", [])
            if len(vcard) < 2:
                continue
            properties = vcard[1]
            for property_item in properties:
                if len(property_item) < 4:
                    continue
                name = str(property_item[0]).lower()
                if name in fields:
                    value = property_item[3]
                    if isinstance(value, list):
                        return " ".join(str(part) for part in value if part)
                    return str(value)
        return ""

    @staticmethod
    def _find_entity_country(entities: list[dict], role: str) -> str:
        for entity in entities:
            roles = [item.lower() for item in entity.get("roles", [])]
            if role not in roles:
                continue
            vcard = entity.get("vcardArray", [])
            if len(vcard) < 2:
                continue
            properties = vcard[1]
            for property_item in properties:
                if len(property_item) < 4:
                    continue
                if str(property_item[0]).lower() != "adr":
                    continue
                value = property_item[3]
                if isinstance(value, list) and value:
                    country = str(value[-1]).strip()
                    if country:
                        return country
        return ""
