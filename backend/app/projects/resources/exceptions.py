# AI declaration: Below 50% AI-generated
import uuid


class ResourceNotFoundError(Exception):
    def __init__(self, resource_id: uuid.UUID):
        super().__init__(f"Resource {resource_id} does not exist")
        self.resource_id = resource_id


class ResourceLinkNotFoundError(Exception):
    def __init__(self, link_id: uuid.UUID):
        super().__init__(f"Resource link {link_id} does not exist")
        self.link_id = link_id
