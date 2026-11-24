__all__ = [
    "CSRArray",
    "CSRMatrix",
    "DIAArray",
    "DIAMatrix",
    "SparseArray",
    "SparseMatrix",
]
from typing import TYPE_CHECKING, Annotated, Any

from quasar_typing.utils import isinstance_validator_lazy

if TYPE_CHECKING:
    from scipy.sparse import (
        sparray,
        spmatrix,
    )
    class SparseArray(sparray): ...
    class SparseMatrix(spmatrix): ...
else:
    type SparseArray = Annotated[
        Any,
        isinstance_validator_lazy("scipy.sparse", "sparray"),
    ]
    type SparseMatrix = Annotated[
        Any,
        isinstance_validator_lazy("scipy.sparse", "spmatrix"),
    ]

# Arrays

type CSRArray = Annotated[
    SparseArray,
    isinstance_validator_lazy("scipy.sparse", "csr_array"),
]
type DIAArray = Annotated[
    SparseArray,
    isinstance_validator_lazy("scipy.sparse", "dia_array"),
]

# Matrices
    
type CSRMatrix = Annotated[
    SparseMatrix,
    isinstance_validator_lazy("scipy.sparse", "csr_matrix"),
]
type DIAMatrix = Annotated[
    SparseMatrix,
    isinstance_validator_lazy("scipy.sparse", "dia_matrix"),
]