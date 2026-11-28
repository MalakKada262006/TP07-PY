from datetime import datetime
import json
import xml.etree.ElementTree as ET


class Horodatable:
    """Mixin fournissant la génération de timestamps."""

    def horodatage(self) -> str:
        return datetime.now().isoformat(sep=" ", timespec="microseconds")


class Serializable:
    """Mixin de sérialisation et désérialisation JSON."""

    def _donnees_serialisables(self) -> dict:
        return {k: v for k, v in self.__dict__.items() if k != "historique"}

    def to_json(self) -> str:
        return json.dumps(self._donnees_serialisables(), ensure_ascii=False)

    @classmethod
    def from_json(cls, json_str: str):
        data = json.loads(json_str)
        return cls(**data)


class Historisable:
    """Mixin conservant un historique des états précédents."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.historique: list[tuple[datetime, dict]] = []

    def enregistrer_etat(self) -> None:
        etat = {k: v for k, v in self.__dict__.items() if k != "historique"}
        self.historique.append((datetime.now(), etat.copy()))


class Journalisable(Horodatable):
    """Mixin de journalisation horodatée."""

    def journaliser(self, message: str) -> None:
        print(f"[Journal] {self.horodatage()}: {message}")


class ExportableCsvMixin:
    """Mixin permettant d'exporter l'objet sur une ligne CSV (point-virgule)."""

    def to_csv(self) -> str:
        donnees = self._donnees_serialisables() if hasattr(self, "_donnees_serialisables") else self.__dict__
        en_tete = ";".join(str(k) for k in donnees.keys())
        valeurs = ";".join(str(v).replace(";", ",") for v in donnees.values())
        return f"{en_tete}\n{valeurs}"


class ExportableXmlMixin:
    """Mixin permettant d'exporter l'objet en XML."""

    def to_xml(self) -> str:
        donnees = self._donnees_serialisables() if hasattr(self, "_donnees_serialisables") else self.__dict__
        racine = ET.Element(self.__class__.__name__)
        for cle, valeur in donnees.items():
            elem = ET.SubElement(racine, str(cle))
            elem.text = str(valeur)
        return ET.tostring(racine, encoding="unicode")


class Contrat(Serializable, Historisable, Journalisable, ExportableCsvMixin, ExportableXmlMixin):
    def __init__(self, id: int, description: str):
        super().__init__()
        self.id = id
        self.description = description

    def modifier(self, nouvelle_desc: str) -> None:
        self.journaliser(f"Modification du contrat {self.id}")
        self.enregistrer_etat()
        self.description = nouvelle_desc


class Commande(Serializable, Historisable, Journalisable, ExportableCsvMixin):
    def __init__(self, id: int, produit: str, montant: float, statut: str = "en_attente"):
        super().__init__()
        self.id = id
        self.produit = produit
        self.montant = float(montant)
        self.statut = statut

    def changer_statut(self, nouveau_statut: str) -> None:
        self.journaliser(f"Commande {self.id} : {self.statut} -> {nouveau_statut}")
        self.enregistrer_etat()
        self.statut = nouveau_statut


class Client(Serializable, Journalisable, ExportableXmlMixin):
    def __init__(self, id: int, nom: str, email: str):
        super().__init__()
        self.id = id
        self.nom = nom
        self.email = email

    def mettre_a_jour_email(self, nouvel_email: str) -> None:
        self.journaliser(f"Mise à jour e-mail du client {self.nom}")
        self.email = nouvel_email


if __name__ == "__main__":
    c = Contrat(1, "Initial")
    c.modifier("Révisé")
    print(c.to_json())
    print("\n--- Export CSV Contrat ---")
    print(c.to_csv())
    print("\n--- Export XML Contrat ---")
    print(c.to_xml())

    print("\n--- Commande ---")
    cmd = Commande(101, "Licence logicielle", 490.0)
    cmd.changer_statut("payee")
    print(cmd.to_json())
    print(cmd.to_csv())

    print("\n--- Client ---")
    cli = Client(12, "Nadia Benali", "nadia@exemple.com")
    cli.mettre_a_jour_email("nadia.benali@exemple.com")
    print(cli.to_json())
    print(cli.to_xml())