import argostranslate.package
import argostranslate.translate
from typing import List

class TranslationService:
    """
    Service for offline text translation using Argos Translate.
    """

    def __init__(self, source: str = "en", target: str = "pl") -> None:
        """
        Prepares the translation engine for a specific language pair.
        """
        self._source = source
        self._target = target
        self._install_packages()

    def _install_packages(self) -> None:
        """Downloads and installs necessary translation data locally."""
        argostranslate.package.update_package_index()
        available_packages = argostranslate.package.get_available_packages()
        package = next(
            filter(lambda x: x.from_code == self._source and x.to_code == self._target, 
                   available_packages)
        )
        argostranslate.package.install_from_path(package.download())

    def translate_batch(self, texts: List[str]) -> List[str]:
        """
        Translates a list of strings efficiently.

        Args:
            texts: List of English strings.

        Returns:
            List of Polish strings.
        """
        return [argostranslate.translate.translate(t, self._source, self._target) for t in texts]