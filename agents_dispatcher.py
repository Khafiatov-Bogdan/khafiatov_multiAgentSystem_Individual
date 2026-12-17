import logging
from thespian.actors import ActorSystem

from reference_book import ReferenceBook
from base_entity import BaseEntity
from message import Message, MessageType
from baker_agent import BakerAgent
from allocator_agent import AllocatorAgent


TYPES_AGENTS = {
    'BAKER': BakerAgent,
    'ALLOCATOR': AllocatorAgent,
}


class AgentsDispatcher:

    def __init__(self, scene, weights=None):
        self.actor_system = ActorSystem()
        self.reference_book = ReferenceBook()
        self.scene = scene
        self.weights = weights or {}

    def add_entity(self, entity: BaseEntity) -> bool:
        entity_type = entity.get_type()

        self.scene.entities[entity_type].append(entity)

        agent_class = TYPES_AGENTS.get(entity_type)
        if not agent_class:
            logging.info('Для типа %s агент не создаётся (сущность только в сцене)',
                         entity_type)
            return True

        self.create_agent(agent_class, entity)
        return True

    def create_agent(self, agent_class, entity):
        agent = self.actor_system.createActor(agent_class)
        self.reference_book.add_agent(entity=entity, agent_address=agent)

        init_data = {
            'dispatcher': self,
            'scene': self.scene,
            'entity': entity,
            'weights': self.weights,
        }
        self.actor_system.tell(agent, Message(MessageType.INITIALIZATION, init_data))