
from pydantic import BaseModel, ConfigDict


class CreateAddress(BaseModel):
    
    address_line1 :str
    address_line2 :str|None= None
    city :str
    province : str
    postal_code :str 
    is_default: bool = False
    
class AddressResponse(BaseModel):
    

    id :int
    customer_id :int
    address_line1 :str
    address_line2: str | None = None
    city :str
    province :str
    postal_code :str
    is_default :bool 
    
    model_config=ConfigDict(from_attributes=True)
    
class UpdateAddress(BaseModel):
    

    address_line1 :str|None=None
    address_line2 :str|None=None
    city :str|None=None
    province :str|None=None
    postal_code :str|None=None
    is_default: bool| None = None