__all__ = [
    "ArtistType",
]

from typing import TYPE_CHECKING, Annotated, Any

if TYPE_CHECKING:
    from matplotlib.artist import Artist
    type ArtistType = Artist
else:
    from quasar_typing.utils import isinstance_validator_lazy
    type ArtistType = Annotated[
        Any,
        isinstance_validator_lazy(
            "matplotlib.artist", "Artist"
        ),
    ]
