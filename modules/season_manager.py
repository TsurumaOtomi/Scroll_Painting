import json
from datetime import date

class SeasonManager:
    def __init__(self, terms_data_path, season_data_path):
        self.terms_data = self._load_json(terms_data_path)
        self.season_data = self._load_json(season_data_path)
        self.current_term = None

    def _load_json(self, path):
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)

    def get_current_solar_term(self):
        if self.current_term:
            return self.current_term
        # Simplified logic: return the first term from the loaded data
        if "terms" in self.terms_data and isinstance(self.terms_data["terms"], list) and len(self.terms_data["terms"]) > 0:
            return self.terms_data["terms"][0] # Return the first term as a placeholder
        # Fallback if no terms are loaded or structure is unexpected
        return {"id": "lichun", "name": "立春", "title": "春回大地", "description": "万物复苏", "cultural_background": "二十四节气之首"}

    def get_current_season(self):
        if self.current_term and self.current_term.get("season"):
            return self.current_term["season"]
        today = date.today()
        month = today.month
        if 3 <= month <= 5:
            return "spring"
        elif 6 <= month <= 8:
            return "summer"
        elif 9 <= month <= 11:
            return "autumn"
        else:
            return "winter"

    def get_season_data(self, season_name):
        return self.season_data.get(season_name, {})

    def get_solar_term_info(self, term_name):
        # terms_data is a dictionary with a "terms" key, which holds a list of term dictionaries
        if "terms" in self.terms_data and isinstance(self.terms_data["terms"], list):
            for term in self.terms_data["terms"]:
                if isinstance(term, dict) and term.get("id") == term_name:
                    self.current_term = term
                    return term
        return {}
