"""Abstract DataProvider interface.

The physics engine depends on this interface — never on GEE, HTTP,
databases, or any specific data source. To add a new backend, implement
DataProvider and swap it in.
"""

from abc import ABC, abstractmethod
from src.data.contract import CityData


class DataProvider(ABC):
    """Abstract base class for supplying city grid data.

    Implementations can fetch from:
    - Google Earth Engine
    - A REST API
    - A database
    - A CSV file
    - Mock/synthetic data
    """

    @abstractmethod
    def get_city_data(self, city: str) -> CityData:
        """Return the full grid dataset for a city.

        Args:
            city: City name (e.g. "Mumbai", "Thane").

        Returns:
            CityData containing all grid cells for the city.

        Raises:
            KeyError: If the city is not available from this provider.
        """
        ...
