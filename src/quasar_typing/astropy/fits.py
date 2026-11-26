__all__ = [
    "BinTableHDUType",
    "HDUListType",
    "ImageHDUType",
    "PrimaryHDUType"
]

from typing import TYPE_CHECKING, Annotated, Any

if TYPE_CHECKING:
    from astropy.io.fits.hdu import (
        BinTableHDU,
        HDUList,
        ImageHDU,
        PrimaryHDU,
    )
    type HDUListType = HDUList
    type PrimaryHDUType = PrimaryHDU
    type ImageHDUType = ImageHDU
    type BinTableHDUType = BinTableHDU
else:
    from quasar_typing.utils import isinstance_validator_lazy

    type HDUListType = Annotated[
        Any,
        isinstance_validator_lazy("astropy.io.fits.hdu", "HDUList"),
    ]
    type PrimaryHDUType = Annotated[
        Any,
        isinstance_validator_lazy("astropy.io.fits.hdu", "PrimaryHDU"),
    ]
    type ImageHDUType = Annotated[
        Any,
        isinstance_validator_lazy("astropy.io.fits.hdu", "ImageHDU"),
    ]
    type BinTableHDUType = Annotated[
        Any,
        isinstance_validator_lazy("astropy.io.fits.hdu", "BinTableHDU"),
    ]