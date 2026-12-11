"""One name per medicine, so that "Amoxycillin" in one document and "amoxicillin trihydrate" in another are the same drug.

Only spelling and salt are removed. Names that could mean different products are left apart, and every merge is
listed in SAME so it can be read and disputed.
"""
import re

SAME = {
    "acetaminophen": "paracetamol", "amoxycillin": "amoxicillin", "frusemide": "furosemide",
    "albuterol": "salbutamol", "epinephrine": "adrenaline", "norepinephrine": "noradrenaline",
    "cetrizine": "cetirizine", "acetyl salicylic acid": "aspirin", "acetylsalicylic acid": "aspirin",
    "minocycine": "minocycline", "rifanpicin": "rifampicin", "inh": "isoniazid", "isoniazide": "isoniazid",
    "cotrimoxazole": "sulfamethoxazole + trimethoprim", "co-trimoxazole": "sulfamethoxazole + trimethoprim",
    "oral rehydration salts": "ors", "oral rehydration salt": "ors", "glyceryl trinitrate": "nitroglycerin",
    "lignocaine": "lidocaine", "levosalbutamol": "levalbuterol", "cefadroxyl": "cefadroxil",
    "dexpanthenol": "d-panthenol", "d-penthenol": "d-panthenol", "vitamin e": "tocopherol",
    "alphatocopherol acetate": "tocopherol", "vitamin e acetate": "tocopherol", "salicyclic acid": "salicylic acid",
    "lactic acid bacillus": "lactobacillus", "lactobacillus sporogenes": "lactobacillus",
    "chlopheniramine": "chlorpheniramine", "ammomium chloride": "ammonium chloride",  # misspelt in the 2023 gazette
    "phenobarbitone": "phenobarbital", "diethylcarbamazin": "diethylcarbamazine", "dec": "diethylcarbamazine", "chlorpheniramine maleate": "chlorpheniramine",
}
SALTS = (r"\b(hydrochloride|hcl|hydrobromide|sulphate|sulfate|maleate|mesylate|besylate|besilate|tartrate|"
         r"succinate|fumarate|citrate|phosphate|acetate|trihydrate|monohydrate|dihydrate|sodium|potassium|calcium|"
         r"disodium|magnesium|bromide|ip|bp|usp)\b")


# Where the "salt" is the drug itself (ferrous sulphate, zinc sulphate, potassium chloride), keep the full name.
IONS = {"", "ferrous", "ferric", "zinc", "magnesium", "antimony", "potassium", "sodium", "calcium", "copper", "silver",
        "aluminium", "aluminum", "chloride", "iron", "lithium", "barium", "bismuth"}


def canonical(name: str) -> str:
    n = name.lower().replace("*", " ")
    n = re.sub(r"\(.*?\)|\[.*?\]", " ", n)
    n = re.sub(r"\d+(\.\d+)?\s*(mg|mcg|μg|g|ml|iu|%)\b.*", " ", n)  # strengths written after the name
    n = re.sub(r"\s+", " ", n).strip(" ,.-")
    if n in SAME:
        return SAME[n]
    n = re.sub(r"^dried ", "", n)
    bare = re.sub(r"\s+", " ", re.sub(SALTS, " ", n)).strip()
    if bare in IONS or bare.split(" ")[-1] in IONS:
        bare = n
    return SAME.get(bare, bare)


def ingredients(text: str) -> frozenset[str]:
    """The ingredient set of a combination written as "A + B + C" (order does not matter)."""
    parts = []
    for p in re.split(r"\s*\+\s*|\s+and\s+(?=[a-z])", text, flags=re.I):
        c = canonical(p)
        parts.extend(c.split(" + ") if " + " in c else [c])
    return frozenset(p for p in parts if p)
