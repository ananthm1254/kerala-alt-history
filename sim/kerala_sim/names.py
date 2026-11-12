"""Name lists for generated people (extracted from politics/candidates.py by T-0110, D14 5.1) and name patterns for firms,
colleges, clubs and papers. One module, so a name is made one way. Politicians keep `candidates.make_name`; the lists are the same objects."""
from __future__ import annotations

NAMES = {
    "savarna": {"m": ["Raghavan", "Madhavan", "Gopalakrishnan", "Narayanan", "Kesavan", "Sankaran", "Parameswaran",
                      "Balakrishnan", "Krishnan", "Vasudevan", "Padmanabhan", "Ramachandran", "Unnikrishnan", "Achuthan",
                      "Govindan", "Damodaran", "Sreekumar", "Radhakrishnan"],
                "f": ["Kalyanikutty Amma", "Lakshmikutty Amma", "Saraswathi Amma", "Devaki Amma", "Parvathi Amma",
                      "Kamalam", "Sarojini", "Leela"],
                "sur": ["Nair", "Pillai", "Menon", "Kurup", "Nambiar", "Warrier", "Panicker", "Unnithan", "Kartha", "Nambisan"]},
    "avarna": {"m": ["Kesavan", "Kumaran", "Raghavan", "Gopalan", "Velayudhan", "Sankaran", "Kunhiraman", "Chathu",
                     "Kannan", "Sreedharan", "Bhaskaran", "Prabhakaran", "Divakaran", "Sukumaran", "Karunakaran", "Vijayan"],
               "f": ["Kalyani", "Janaki", "Madhavi", "Devaki", "Gouri", "Sarada", "Bharathi"],
               "sur": ["", "", "", "Panicker", "Vaidyar", "Asan", "Channar"]},
    "bonded": {"m": ["Chathan", "Kunjan", "Ayyappan", "Kandan", "Velayudhan", "Kunhan", "Chadayan", "Kochukunju",
                     "Thevan", "Kumaran", "Raman", "Kali Kannan"],
               "f": ["Kali", "Chirutha", "Neeli", "Kurumba", "Karthiayani", "Thankamma"], "sur": [""]},
    "christian": {"m": ["Thomas", "Joseph", "George", "Mathew", "Varghese", "John", "Chacko", "Ouseph", "Kurian",
                        "Philip", "Abraham", "Jacob", "Itty", "Mani", "Antony", "Paul"],
                  "f": ["Mary", "Annamma", "Achamma", "Thresia", "Elizabeth", "Aleyamma", "Rosamma"],
                  "sur": ["Kurian", "Chacko", "Mathai", "Varkey", "Thomas", "Joseph", "Abraham", "Mathew", "Pothen"]},
    "muslim": {"m": ["Muhammad", "Abdul Khader", "Ahmed", "Moideen", "Kunhi Muhammad", "Ibrahim", "Hassan", "Abdulla",
                     "Ali", "Usman", "Mammu", "Pocker", "Koya", "Abdurahiman", "Seethi"],
               "f": ["Fathima", "Ayisha", "Khadeeja", "Beevi", "Pathumma", "Zainaba"],
               "sur": ["Kutty", "Haji", "Koya", "Sahib", "Musaliar", "Moulavi", ""]},
}
CANARA = {"m": ["Ramanna", "Narayana", "Krishna", "Venkatesha", "Sanjeeva", "Shankara", "Manjunatha", "Annappa",
                "Gopala", "Sadashiva"], "f": ["Sarojini", "Kamala", "Sharada", "Leelavathi"],
          "sur": ["Shetty", "Rai", "Bhat", "Hegde", "Pai", "Poojary", "Alva", "Kamath", "Shenoy", "Ballal"],
          "christian": ["Lobo", "D'Souza", "Pinto", "Fernandes", "Rodrigues", "Saldanha"],
          "muslim": ["Byari", "Saheb", "Haji"]}
TAMIL = {"m": ["Subramaniam", "Thanu", "Kumaraswamy", "Sivan", "Murugan", "Ponnaiah", "Arumugam", "Muthu", "Natesan"],
         "f": ["Meenakshi", "Kamakshi", "Ponnammal"], "sur": ["Nadar", "Pillai", "Chettiar", "Asari", ""],
         "christian": ["Gnanamuthu", "Devadoss", "Selvaraj", "Ponnappan"]}

# --- patterns for bodies (T-0110): invented names built from places and trades, never from a real person's name
PLACES = ["Alwaye", "Kottayam", "Quilon", "Trichur", "Calicut", "Cannanore", "Palghat", "Alleppey", "Trivandrum", "Cochin",
          "Tellicherry", "Mangalore", "Kunnamkulam", "Perumbavoor", "Changanacherry", "Tiruvalla", "Kayamkulam", "Payyanur",
          "Ponnani", "Badagara", "Neyyattinkara", "Muvattupuzha", "Irinjalakuda", "Koduvally"]
SECTOR_WORDS = {
    "modern_mfg": ["Chemicals", "Textiles", "Engineering Works", "Glass Works", "Tyres", "Rayons", "Alloys", "Paper Mills", "Cement"],
    "plantations": ["Plantations", "Estates", "Tea Company", "Rubber Estates", "Planting Company"],
    "cashew": ["Cashew Company", "Cashew Factory", "Nut Exports", "Cashew Industries"],
    "coconut_coir": ["Coir Works", "Coir Company", "Coconut Oil Mills", "Coir Exports", "Matting Company"],
    "light_mfg": ["Tile Works", "Plywood Mills", "Soap Works", "Match Works", "Hosiery Mills", "Sawmills", "Oil Mills"],
}
SUFFIX = ["Ltd", "Co. Ltd", "(Pvt) Ltd", "& Sons", "Brothers"]
COLLEGE_KINDS = ["Arts and Science College", "Teachers' Training College", "Polytechnic", "Engineering College", "Law College"]
CLUB_KINDS = ["Football Club", "Sports Club", "Athletic Club", "Cricket Club", "Arts and Sports Club"]
PAPER_KINDS = ["Daily", "Weekly", "Herald", "Times", "Mail"]
UNION_KINDS = ["Workers' Union", "Labour Union", "Karshaka Thozhilali Union", "Employees' Association"]


class NameBook:
    """Makes names that are unique against `taken` (a set of names already in the registry). The caller passes its own rng."""

    def __init__(self, taken: set[str]) -> None:
        self.taken = taken

    def _unique(self, make) -> str:
        for n in range(60):
            nm = make()
            if nm not in self.taken:
                self.taken.add(nm)
                return nm
        nm = f"{make()} No. {len(self.taken)}"
        self.taken.add(nm)
        return nm

    def firm(self, rng, sector: str) -> str:
        w = SECTOR_WORDS.get(sector, SECTOR_WORDS["light_mfg"])
        return self._unique(lambda: f"{rng.choice(PLACES)} {rng.choice(w)} {rng.choice(SUFFIX)}")

    def college(self, rng) -> str:
        return self._unique(lambda: f"{rng.choice(PLACES)} {rng.choice(COLLEGE_KINDS)}")

    def club(self, rng) -> str:
        return self._unique(lambda: f"{rng.choice(PLACES)} {rng.choice(CLUB_KINDS)}")

    def paper(self, rng) -> str:
        return self._unique(lambda: f"{rng.choice(PLACES)} {rng.choice(PAPER_KINDS)}")

    def union(self, rng, trade: str) -> str:
        return self._unique(lambda: f"{rng.choice(PLACES)} {trade} {rng.choice(UNION_KINDS)}")

    def person(self, rng, community: str, sex: str = "m", region: str = "") -> str:
        from .politics.candidates import make_name
        return self._unique(lambda: make_name(rng, community, sex, region))
