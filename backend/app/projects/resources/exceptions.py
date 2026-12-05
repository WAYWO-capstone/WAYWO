import uuid


class ResourceNotFoundError(Exception):
    def __init__(self, resource_id: uuid.UUID):
        super().__init__(f"Resource {resource_id} does not exist")
        self.resource_id = resource_id
