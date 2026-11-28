import copy
import datetime


class ValidationMixin:
    """Mixin vérifiant que le titre d'une tâche est renseigné et non vide."""

    def valider_titre(self, titre: str) -> str:
        if not isinstance(titre, str) or not titre.strip():
            raise ValueError("Le titre de la tâche est obligatoire et ne peut pas être vide.")
        return titre.strip()


class HistoriqueMixin:
    """Mixin enregistrant chaque version antérieure de la description."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._historique: list[dict] = []

    def enregistrer_version(self, ancienne_description: str, date_modif: datetime.datetime | None = None) -> None:
        copie_description = copy.deepcopy(ancienne_description)
        horodatage = date_modif or datetime.datetime.now()
        self._historique.append(
            {
                "date": horodatage,
                "description": copie_description,
            }
        )

    def afficher_historique(self) -> None:
        titre_tache = getattr(self, "titre", "Tâche")
        print(f"=== Historique des versions — {titre_tache} ===")
        if not self._historique:
            print("  Aucune modification enregistrée.")
            return
        for idx, entree in enumerate(self._historique, start=1):
            date_str = entree["date"].strftime("%Y-%m-%d %H:%M:%S.%f")
            print(f"  v{idx} [{date_str}] : {entree['description']}")


class JournalisationMixin:
    """Mixin affichant dans la console une trace horodatée des actions."""

    def journaliser(self, action: str) -> None:
        maintenant = datetime.datetime.now()
        print(f"[JOURNAL] {maintenant} — {action}")


class Tache(ValidationMixin, HistoriqueMixin, JournalisationMixin):
    """Classe principale composée des mixins de validation, d'historique et de journalisation."""

    def __init__(self, titre: str, description: str, date_creation: datetime.datetime | None = None):
        super().__init__()
        self.titre = self.valider_titre(titre)
        self.description = copy.deepcopy(description)
        self.date_creation = date_creation or datetime.datetime.now()
        self.journaliser(f"Création de la tâche '{self.titre}'")

    def mettre_a_jour(self, nouvelle_description: str) -> None:
        self.enregistrer_version(self.description, datetime.datetime.now())
        self.description = copy.deepcopy(nouvelle_description)
        self.journaliser(f"Mise à jour de la tâche '{self.titre}'")


if __name__ == "__main__":
    tache = Tache(
        titre="Rédiger le rapport trimestriel",
        description="Version brouillon avec chiffres provisoires.",
    )
    tache.mettre_a_jour("Version intermédiaire avec données financières validées.")
    tache.mettre_a_jour("Version finale prête pour validation.")

    print(f"\nDescription actuelle : {tache.description}\n")
    tache.afficher_historique()