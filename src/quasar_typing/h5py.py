__all__ = [
    "AttributeManagerType",
    "DatasetType",
    "FileType",
    "GroupType",
]

from typing import TYPE_CHECKING, Annotated, Any

from quasar_typing.utils import (
    check_module,
    isinstance_validator_lazy,
)

check_module("h5py", "quasar_typing.h5py")

if TYPE_CHECKING:
    from h5py import AttributeManager, Dataset, File, Group
    type AttributeManagerType = AttributeManager
    type DatasetType = Dataset
    type GroupType = Group
    type FileType = File
else:
    type AttributeManagerType = Annotated[
        Any,
        isinstance_validator_lazy("h5py", "AttributeManager"),
    ]
    type DatasetType = Annotated[
        Any,
        isinstance_validator_lazy("h5py", "Dataset"),
    ]
    type GroupType = Annotated[
        Any,
        isinstance_validator_lazy("h5py", "Group"),
    ]
    type FileType = Annotated[
        Any,
        isinstance_validator_lazy("h5py", "File"),
    ]