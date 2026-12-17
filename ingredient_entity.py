from base_entity import BaseEntity


class IngredientEntity(BaseEntity):
    """Сущность ингредиента: имя + количество на складе."""

    def __init__(self, onto_desc: dict, init_dict_data: dict, scene=None):
        super().__init__(onto_desc, scene)
        self.name = init_dict_data.get('Название')
        self.quantity = float(init_dict_data.get('Количество', 0))
        self.uri = 'Ingredient' + str(self.name)

    def get_type(self):
        return 'INGREDIENT'
