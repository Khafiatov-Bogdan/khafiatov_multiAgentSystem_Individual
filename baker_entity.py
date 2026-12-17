from base_entity import BaseEntity


class BakerEntity(BaseEntity):

    def __init__(self, onto_desc: dict, init_dict_data: dict, scene=None):
        super().__init__(onto_desc, scene)
        self.name = init_dict_data.get('Имя')
        self.recipe = init_dict_data.get('Рецепт', {})
        self.speed = float(init_dict_data.get('Скорость', 1.0))
        self.price = float(init_dict_data.get('Цена порции', 1.0))

        self.reservation_portions = int(init_dict_data.get('Резерв порций', 1))
        self.reservation_revenue = float(init_dict_data.get('Резерв выручки', 0))

        self.concession_step = int(init_dict_data.get('Шаг уступки', 1))

        self.current_bid_portions = 0
        self.current_bid_price = self.price

        self.portions = 0
        self.revenue = 0.0
        self.received = {}
        self.uri = 'Baker' + str(self.name)

    def get_type(self):
        return 'BAKER'