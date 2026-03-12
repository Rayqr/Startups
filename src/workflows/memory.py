class ConversationMemory:
    def __init__(self):
        self.last_company_name = None
        self.last_company_name_2 = None
        self.last_market = None
        self.last_country_code = None
        self.last_tool_name = None

    def get_memory(self):
        return {
            "last_company_name": self.last_company_name,
            "last_company_name_2": self.last_company_name_2,
            "last_market": self.last_market,
            "last_country_code": self.last_country_code,
            "last_tool_name": self.last_tool_name,
        }

    def update(
        self,
        company_name=None,
        company_name_2=None,
        market=None,
        country_code=None,
        tool_name=None,
    ):
        if company_name:
            self.last_company_name = company_name
        if company_name_2:
            self.last_company_name_2 = company_name_2
        if market:
            self.last_market = market
        if country_code:
            self.last_country_code = country_code
        if tool_name:
            self.last_tool_name = tool_name
