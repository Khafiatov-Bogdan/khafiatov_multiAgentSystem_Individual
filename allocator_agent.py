import logging

from agent_base import AgentBase
from message import Message, MessageType
from strategies import evaluate_bids, auction_with_guarantee


class AllocatorAgent(AgentBase):

    def __init__(self):
        super().__init__()
        self.name = 'Агент-распределитель'
        self.subscribe(MessageType.BID, self.handle_bid)
        self.subscribe(MessageType.ACCEPT, self.handle_accept)
        self.subscribe(MessageType.REJECT, self.handle_reject)
        self.subscribe(MessageType.PRODUCTION_REPORT, self.handle_production_report)

        self.expected_bakers = 0
        self.iteration = 0
        self.max_iterations = 5

        self.bids = {}
        self.counter_offers = {}
        self.responses = {}
        self.agreed = {}

    def handle_init_message(self, message, sender):
        super().handle_init_message(message, sender)

        self.expected_bakers = len(self.scene.get_entities_by_type('BAKER'))
        logging.info('%s: начинаю переговоры с %d пекарями',
                     self.name, self.expected_bakers)

        self.__start_cfp()

    def __start_cfp(self):
        self.iteration += 1
        if self.iteration > self.max_iterations:
            logging.info('%s: лимит итераций, завершаю', self.name)
            self.__finish_negotiation()
            return

        stock = {ing.name: ing.quantity
                 for ing in self.scene.get_entities_by_type('INGREDIENT')}

        logging.info('%s: === ИТЕРАЦИЯ %d === CFP, склад: %s',
                     self.name, self.iteration, stock)

        self.bids.clear()
        self.counter_offers.clear()
        self.responses.clear()

        for baker in self.scene.get_entities_by_type('BAKER'):
            addr = self.dispatcher.reference_book.get_address(baker)
            if addr:
                self.send(addr, Message(MessageType.CFP, {
                    'stock': stock,
                    'iteration': self.iteration,
                }))

    def handle_bid(self, message, sender):
        data = message.msg_body
        baker_name = data['baker_name']
        portions = data['portions']
        price = data['price']

        logging.info('%s ← BID от %s: порций=%d, цена=%.2f',
                     self.name, baker_name, portions, price)

        self.bids[baker_name] = {
            'portions': portions,
            'price': price,
            'recipe': data['recipe'],
        }

        if len(self.bids) >= self.expected_bakers:
            self.__evaluate_bids()

    def __evaluate_bids(self):
        ingredients = self.scene.get_entities_by_type('INGREDIENT')
        can_satisfy, allocation = evaluate_bids(self.bids, ingredients)

        if can_satisfy:
            logging.info('%s: склада хватает на все заявки — DEAL', self.name)
            self.agreed = allocation
            self.__finish_negotiation()
            return

        allocation = auction_with_guarantee(self.bids, ingredients, min_portions=1)
        logging.info('%s: склада не хватает, аукцион с гарантией → COUNTER: %s',
                     self.name, allocation)

        self.counter_offers = allocation
        self.responses.clear()

        for baker in self.scene.get_entities_by_type('BAKER'):
            addr = self.dispatcher.reference_book.get_address(baker)
            if addr:
                self.send(addr, Message(MessageType.COUNTER, {
                    'portions': allocation.get(baker.name, 0),
                    'iteration': self.iteration,
                }))

    def handle_accept(self, message, sender):
        data = message.msg_body
        baker_name = data['baker_name']
        logging.info('%s ← ACCEPT от %s', self.name, baker_name)
        self.responses[baker_name] = 'ACCEPT'
        self.__check_responses()

    def handle_reject(self, message, sender):
        data = message.msg_body
        baker_name = data['baker_name']
        logging.info('%s ← REJECT от %s', self.name, baker_name)
        self.responses[baker_name] = 'REJECT'
        self.__check_responses()

    def __check_responses(self):
        if len(self.responses) < self.expected_bakers:
            return

        if all(r == 'ACCEPT' for r in self.responses.values()):
            logging.info('%s: все приняли COUNTER — DEAL', self.name)
            self.agreed = dict(self.counter_offers)
            self.__finish_negotiation()
        else:
            logging.info('%s: есть отказы, начинаю новую итерацию', self.name)
            self.__start_cfp()

    def __finish_negotiation(self):
        ingredients = self.scene.get_entities_by_type('INGREDIENT')
        stock = {ing.name: ing.quantity for ing in ingredients}

        total_need = {}
        for baker in self.scene.get_entities_by_type('BAKER'):
            portions = self.agreed.get(baker.name, 0)
            for ing_name, need in baker.recipe.items():
                total_need[ing_name] = total_need.get(ing_name, 0) + need * portions

        for ing_name, need in total_need.items():
            if need > stock.get(ing_name, 0):
                logging.error('%s: не хватает %s: нужно %.1f, есть %.1f',
                              self.name, ing_name, need, stock.get(ing_name, 0))
                scale = stock.get(ing_name, 0) / need
                for name in self.agreed:
                    self.agreed[name] = int(self.agreed[name] * scale)
                break

        for baker in self.scene.get_entities_by_type('BAKER'):
            portions = self.agreed.get(baker.name, 0)
            addr = self.dispatcher.reference_book.get_address(baker)
            if addr:
                self.send(addr, Message(MessageType.DEAL, {'portions': portions}))

        for baker in self.scene.get_entities_by_type('BAKER'):
            portions = self.agreed.get(baker.name, 0)
            for ing_name, need in baker.recipe.items():
                for ing in ingredients:
                    if ing.name == ing_name:
                        ing.quantity -= need * portions

        logging.info('%s: переговоры завершены, итог: %s', self.name, self.agreed)

    def handle_production_report(self, message, sender):
        data = message.msg_body
        baker = data.get('baker')
        portions = data.get('portions', 0)
        revenue = data.get('revenue', 0.0)
        logging.info('%s ← PRODUCTION_REPORT от %s: %d порций, %.2f',
                     self.name, baker.name, portions, revenue)