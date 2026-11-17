"""Delete APIs reject invalid or missing identifiers without raw database errors."""

import importlib
import uuid

import pytest

from error_handling.error_main import ValidationError, WrongFieldError


DELETE_APIS = [
    ("customer", "delete_customer", "customerId"),
    ("equipment", "delete_equipment", "equipmentId"),
    ("inventory", "delete_inventory", "partId"),
    ("users", "delete_user", "id"),
    ("work_order", "delete_work_order", "workOrderId"),
]


def call_delete(load_repository, repository_name, function_name, layer, **criteria):
    repository = load_repository(repository_name)
    if layer == "repository":
        return getattr(repository, function_name + "_repo")(**criteria)

    service = importlib.import_module(f"services.{repository_name}_service")
    if repository_name == "users" and "id" in criteria:
        criteria["userId"] = criteria.pop("id")
    return getattr(service, function_name)(**criteria)


@pytest.mark.parametrize("layer", ["repository", "service"])
@pytest.mark.parametrize("repository_name,function_name,id_field", DELETE_APIS)
@pytest.mark.parametrize("invalid_id", [None, "", "   ", "invalid-uuid", 123, False])
def test_delete_rejects_invalid_id(load_repository, repository_name, function_name, id_field, invalid_id, layer):
    with pytest.raises(WrongFieldError):
        call_delete(load_repository, repository_name, function_name, layer, **{id_field: invalid_id})


@pytest.mark.parametrize("layer", ["repository", "service"])
@pytest.mark.parametrize("repository_name,function_name,id_field", DELETE_APIS)
def test_delete_rejects_unknown_id(load_repository, repository_name, function_name, id_field, layer):
    with pytest.raises(ValidationError):
        call_delete(load_repository, repository_name, function_name, layer, **{id_field: uuid.uuid4()})


@pytest.mark.parametrize("layer", ["repository", "service"])
@pytest.mark.parametrize("repository_name,function_name,id_field", DELETE_APIS)
def test_delete_requires_identifier(load_repository, repository_name, function_name, id_field, layer):
    with pytest.raises(WrongFieldError):
        call_delete(load_repository, repository_name, function_name, layer)


@pytest.mark.parametrize("layer", ["repository", "service"])
@pytest.mark.parametrize("repository_name,function_name,field", [
    ("customer", "delete_customer", "customerEmail"),
    ("equipment", "delete_equipment", "vin"),
    ("inventory", "delete_inventory", "partNum"),
    ("users", "delete_user", "username"),
])
@pytest.mark.parametrize("value", ["", "   ", 123, False])
def test_delete_rejects_invalid_alternate_identifier(load_repository, repository_name, function_name, field, value, layer):
    with pytest.raises(WrongFieldError):
        call_delete(load_repository, repository_name, function_name, layer, **{field: value})


@pytest.mark.parametrize("layer", ["repository", "service"])
@pytest.mark.parametrize("repository_name,function_name,field", [
    ("customer", "delete_customer", "customerEmail"),
    ("equipment", "delete_equipment", "vin"),
    ("inventory", "delete_inventory", "partNum"),
    ("users", "delete_user", "username"),
])
def test_delete_rejects_unknown_alternate_identifier(load_repository, repository_name, function_name, field, layer):
    with pytest.raises(WrongFieldError):
        call_delete(load_repository, repository_name, function_name, layer, **{field: "missing"})
