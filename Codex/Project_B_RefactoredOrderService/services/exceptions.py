from __future__ import annotations

from dataclasses import dataclass


@dataclass
class ServiceError(Exception):
    code: str
    message: str = ""

    def __str__(self) -> str:  # pragma: no cover - repr
        return f"{self.code}: {self.message}" if self.message else self.code


class OrderValidationError(ServiceError):
    pass


class InventoryError(ServiceError):
    pass


class DiscountError(ServiceError):
    pass


class RepositoryError(ServiceError):
    pass
