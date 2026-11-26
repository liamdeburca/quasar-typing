__all__ = [
    "CSRArray",
    "CSRMatrix",
    "DIAArray",
    "DIAMatrix",
    "SparseArray",
    "SparseMatrix",
]
from typing import TYPE_CHECKING, Annotated, Any

if TYPE_CHECKING:
    from scipy.sparse import (
        csr_array,
        csr_matrix,
        dia_array,
        dia_matrix,
        sparray,
        spmatrix,
    )
    type SparseArray = sparray
    type SparseMatrix = spmatrix
    type CSRArray = csr_array
    type DIAArray = dia_array
    type CSRMatrix = csr_matrix
    type DIAMatrix = dia_matrix
else:
    from quasar_typing.utils import isinstance_validator_lazy
    type SparseArray = Annotated[
        Any,
        isinstance_validator_lazy("scipy.sparse", "sparray"),
    ]
    type SparseMatrix = Annotated[
        Any,
        isinstance_validator_lazy("scipy.sparse", "spmatrix"),
    ]
    type CSRArray = Annotated[
        SparseArray,
        isinstance_validator_lazy("scipy.sparse", "csr_array"),
    ]
    type DIAArray = Annotated[
        SparseArray,
        isinstance_validator_lazy("scipy.sparse", "dia_array"),
    ]        
    type CSRMatrix = Annotated[
        SparseMatrix,
        isinstance_validator_lazy("scipy.sparse", "csr_matrix"),
    ]
    type DIAMatrix = Annotated[
        SparseMatrix,
        isinstance_validator_lazy("scipy.sparse", "dia_matrix"),
    ]