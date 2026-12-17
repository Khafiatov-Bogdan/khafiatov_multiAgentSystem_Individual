import logging
import math

from agent_base import AgentBase
from message import Message, MessageType


class BakerAgent(AgentBase):

    def __init__(self):
        super().__init__()
        self.name = 'Агент пекаря'
        self.subscribe(MessageType.CFP, self.handle_cfp)
        self.subscribe(MessageType.COUNTER, self.handle_counter)
        self.subscribe(MessageType.DEAL, self.handle_deal)

        self.last_cfp_stock = {}

    def handle_cfp(self, message, sender):
        data = message.msg_body
        stock = data.get('stock', {})
        self.last_cfp_stock = stock

        max_by_time = math.floor(self.entity.speed * 10)
        max_by_stock = min(
            int(stock.get(ing_name, 0) // need)
            for ing_name, need in self.entity.recipe.items()
        ) if self.entity.recipe else 0

        max_portions = min(max_by_time, max_by_stock)

        if self.entity.current_bid_portions > 0:
            portions = min(max_portions, self.entity.current_bid_portions)
        else:
            portions = max_portions

        price = self.entity.price
        self.entity.current_bid_portions = portions
        self.entity.current_bid_price = price

        logging.info('%s ← CFP (итерация %d), склад=%s → BID: порций=%d, цена=%.2f',
                     self.name, data.get('iteration'), stock, portions, price)

        self.send(sender, Message(MessageType.BID, {
            'baker_name': self.entity.name,
            'portions': portions,
            'price': price,
            'recipe': self.entity.recipe,
        }))

    def handle_counter(self, message, sender):
        data = message.msg_body
        offered = data.get('portions', 0)

        revenue = offered * self.entity.price
        min_portions = self.entity.reservation_portions
        min_revenue = self.entity.reservation_revenue

        logging.info('%s ← COUNTER: порций=%d (выручка %.2f), резерв: %d порций / %.2f',
                     self.name, offered, revenue, min_portions, min_revenue)

        if offered >= min_portions and revenue >= min_revenue:
            logging.info('%s: принимаю COUNTER', self.name)
            self.send(sender, Message(MessageType.ACCEPT, {
                'baker_name': self.entity.name,
            }))
            return

        logging.info('%s: отклоняю COUNTER, пробую уступить', self.name)
        self.send(sender, Message(MessageType.REJECT, {
            'baker_name': self.entity.name,
        }))

        if offered < min_portions:
            new_portions = max(1, offered - self.entity.concession_step)
            self.entity.current_bid_portions = new_portions
            logging.info('%s: уступка по количеству → %d порций',
                         self.name, new_portions)
        else:
            new_price = max(1.0, self.entity.price - self.entity.concession_step)
            self.entity.price = new_price
            self.entity.current_bid_price = new_price
            logging.info('%s: уступка по цене → %.2f', self.name, new_price)

    def handle_deal(self, message, sender):
        data = message.msg_body
        portions = data.get('portions', 0)

        self.entity.portions += portions
        revenue = portions * self.entity.price
        self.entity.revenue += revenue

        logging.info('%s ← DEAL: порций=%d, выручка=%.2f (всего: %d порций, %.2f)',
                     self.name, portions, revenue,
                     self.entity.portions, self.entity.revenue)

        allocator = self.__find_allocator()
        if allocator:
            addr = self.dispatcher.reference_book.get_address(allocator)
            if addr:
                self.send(addr, Message(MessageType.PRODUCTION_REPORT, {
                    'baker': self.entity,
                    'portions': portions,
                    'revenue': revenue,
                }))

    def __find_allocator(self):
        allocators = self.scene.get_entities_by_type('ALLOCATOR')
        return allocators[0] if allocators else None