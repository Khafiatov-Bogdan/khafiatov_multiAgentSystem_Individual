from base_entity import BaseEntity


class AllocatorEntity(BaseEntity):

    def __init__(self, onto_desc: dict, init_dict_data: dict = None, scene=None):
        super().__init__(onto_desc, scene)
        self.name = (init_dict_data or {}).get('Имя', 'Распределитель')
        self.uri = 'Allocator1'

    def get_type(self):
        return 'ALLOCATOR'