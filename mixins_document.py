from abc import ABC, abstractmethod
from datetime import datetime
import json


class Horodatable:
    """Mixin fournissant une méthode d'horodatage."""

    def horodatage(self) -> str:
        ts = datetime.now().isoformat(sep=" ", timespec="microseconds")
        print(f"[LOG] Action à {ts}")
        return ts


class Validable(ABC):
    """Mixin de validation avec contrat abstrait et validation par défaut."""

    @abstractmethod
    def est_valide(self) -> bool:
        """Indique si l'objet satisfait les règles métier minimales."""

    def valider(self) -> None:
        if not getattr(self, "titre", None) or not str(self.titre).strip():
            raise ValueError("Titre manquant")
        if not self.est_valide():
            raise ValueError("Validation métier échouée")
        print("Validation OK")


class Serializable(ABC):
    """Mixin permettant de sérialiser l'objet en JSON."""

    @abstractmethod
    def vers_dictionnaire(self) -> dict:
        """Retourne une représentation dictionnaire sérialisable en JSON."""

    def to_json(self) -> str:
        return json.dumps(self.vers_dictionnaire(), ensure_ascii=False)


class Historisable:
    """Mixin conservant l'historique des actions effectuées sur l'objet."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._historique: list[dict[str, str]] = []

    def enregistrer_action(self, action: str) -> None:
        entree = {
            "date": datetime.now().isoformat(sep=" ", timespec="seconds"),
            "action": action,
        }
        self._historique.append(entree)

    @property
    def historique(self) -> list[dict[str, str]]:
        return list(self._historique)

    def afficher_historique(self) -> None:
        print(f"--- Historique ({getattr(self, 'titre', self.__class__.__name__)}) ---")
        for item in self._historique:
            print(f"  [{item['date']}] {item['action']}")


class Document(Horodatable, Validable, Serializable, Historisable):
    """Classe principale enrichie par composition de mixins."""

    def __init__(self, titre: str, contenu: str):
        self.titre = titre
        self.contenu = contenu
        super().__init__()
        self.enregistrer_action("Création du document")

    def est_valide(self) -> bool:
        return bool(self.contenu and str(self.contenu).strip())

    def vers_dictionnaire(self) -> dict:
        return {
            "titre": self.titre,
            "contenu": self.contenu,
        }

    def sauvegarder(self) -> None:
        self.horodatage()
        self.valider()
        self.enregistrer_action(f"Sauvegarde de '{self.titre}'")
        print(f"Document '{self.titre}' sauvegardé.")


if __name__ == "__main__":
    doc = Document("Rapport", "Contenu important")
    doc.sauvegarder()

    print("\nJSON :", doc.to_json())
    print()
    doc.afficher_historique()