"""
Base class for source data parsers.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, List
from src.models import RawSourceRecord

class BaseParser(ABC):
    """
    Abstract Base Parser that all specific source parsers extend.
    """
    
    @abstractmethod
    def parse(self, content: str, source_name: str) -> List[RawSourceRecord]:
        """
        Parses raw file/blob content and returns standardized RawSourceRecords.
        """
        pass
