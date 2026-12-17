import logging
import time

from scene import Scene
from ingredient_entity import IngredientEntity
from baker_entity import BakerEntity
from allocator_entity import AllocatorEntity
from agents_dispatcher import AgentsDispatcher


TIME_LIMIT = 10


def main():
    logging.basicConfig(level=logging.INFO,
                        format='%(asctime)s [%(levelname)s] %(message)s')

    scene = Scene()
    dispatcher = AgentsDispatcher(scene, weights={'time_limit': TIME_LIMIT})

    stock = [
        {'Название': 'мука',  'Количество': 20},
        {'Название': 'яйца',  'Количество': 15},
        {'Название': 'масло', 'Количество': 10},
        {'Название': 'сахар', 'Количество': 5},
    ]
    for row in stock:
        dispatcher.add_entity(IngredientEntity({}, row, scene))

    bakers = [
        {'Имя': 'Пекарь A', 'Рецепт': {'мука': 2, 'яйца': 1},
         'Скорость': 1.0, 'Цена порции': 10,
         'Резерв порций': 1, 'Резерв выручки': 10, 'Шаг уступки': 1},
        {'Имя': 'Пекарь B', 'Рецепт': {'мука': 3, 'масло': 2},
         'Скорость': 2.0, 'Цена порции': 15,
         'Резерв порций': 2, 'Резерв выручки': 30, 'Шаг уступки': 1},
        {'Имя': 'Пекарь C', 'Рецепт': {'мука': 1, 'яйца': 2, 'сахар': 1},
         'Скорость': 1.5, 'Цена порции': 25,
         'Резерв порций': 3, 'Резерв выручки': 60, 'Шаг уступки': 1},
    ]
    for row in bakers:
        dispatcher.add_entity(BakerEntity({}, row, scene))

    dispatcher.add_entity(AllocatorEntity({}, {'Имя': 'Распределитель'}, scene))

    time.sleep(3)

    print('\n' + '=' * 50)
    print('ИТОГИ ПЕКАРНИ')
    print('=' * 50)
    total_revenue = 0.0
    for baker in scene.get_entities_by_type('BAKER'):
        print(f'{baker.name}: порций = {baker.portions}, '
              f'выручка = {baker.revenue:.2f}')
        total_revenue += baker.revenue
    print(f'\nОБЩАЯ ВЫРУЧКА: {total_revenue:.2f}')

    print('\nОстатки на складе:')
    for ing in scene.get_entities_by_type('INGREDIENT'):
        print(f'  {ing.name}: {ing.quantity:.2f}')

    dispatcher.actor_system.shutdown()


if __name__ == '__main__':
    main()