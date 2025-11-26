from dataclasses import dataclass

import simplejson as json


@dataclass
class CaseData:
    case_id: str = None
    iin: int = None
    parsed_data: list = None
    alternate_case_id: str = None

    def json(self) -> str:
        return json.dumps(self.__dict__, ensure_ascii=False, indent=4)
