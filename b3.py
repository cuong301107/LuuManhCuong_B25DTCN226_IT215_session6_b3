from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI()

rooms = [
    {"id": 1, "code": "R101", "name": "Room 101", "capacity": 30, "status": "AVAILABLE"},
    {"id": 2, "code": "R102", "name": "Room 102", "capacity": 20, "status": "AVAILABLE"},
    {"id": 3, "code": "R103", "name": "Room 103", "capacity": 40, "status": "MAINTENANCE"}
]

room_bookings = [
    {
        "id": 1,
        "room_id": 1,
        "class_name": "Python Basic",
        "student_count": 25,
        "date": "2026-07-01",
        "slot": "MORNING"
    }
]

class Room(BaseModel):
    id: int
    code: str
    name: str = Field(min_length=1)
    capacity: int = Field(gt=0)
    status: str

class RoomBooking(BaseModel):
    id: int
    room_id: int
    class_name: str = Field(min_length=1)
    student_count: int = Field(gt=0)
    date: str
    slot: str

@app.post("/rooms")
def add_room(new: Room):
    if new.status not in ["AVAILABLE", "IN_USE", "MAINTENANCE"]:
        raise HTTPException(status_code=400, detail="Status không hợp lệ")
    for r in rooms:
        if r["code"] == new.code:
            raise HTTPException(status_code=400, detail="Code trùng")
    rooms.append(new.dict())
    return new

@app.get("/rooms")
def get_rooms(keyword: str = None, status: str = None, min_capacity: int = None):
    result = rooms

    if keyword:
        k = keyword.lower()
        result = [r for r in result if k in r["code"].lower() or k in r["name"].lower()]

    if status:
        result = [r for r in result if r["status"] == status]

    if min_capacity is not None:
        result = [r for r in result if r["capacity"] >= min_capacity]

    return result

@app.get("/rooms/{room_id}")
def get_room(room_id: int):
    for r in rooms:
        if r["id"] == room_id:
            return r
    raise HTTPException(status_code=404, detail="Room not found")

@app.put("/rooms/{room_id}")
def update_room(room_id: int, data: Room):
    if data.status not in ["AVAILABLE", "IN_USE", "MAINTENANCE"]:
        raise HTTPException(status_code=400, detail="Status không hợp lệ")

    for i, r in enumerate(rooms):
        if r["id"] == room_id:
            for other in rooms:
                if other["code"] == data.code and other["id"] != room_id:
                    raise HTTPException(status_code=400, detail="Code trùng")
            rooms[i] = data.dict()
            return data

    raise HTTPException(status_code=404, detail="Room not found")


@app.delete("/rooms/{room_id}")
def delete_room(room_id: int):
    for r in rooms:
        if r["id"] == room_id:
            rooms.remove(r)
            return {"message": "Đã xóa"}
    raise HTTPException(status_code=404, detail="Room not found")

@app.post("/room-bookings")
def add_booking(new: RoomBooking):
    if new.slot not in ["MORNING", "AFTERNOON", "EVENING"]:
        raise HTTPException(status_code=400, detail="Slot không hợp lệ")

    room = None
    for r in rooms:
        if r["id"] == new.room_id:
            room = r
            break

    if room is None:
        raise HTTPException(status_code=404, detail="Room not found")

    if room["status"] != "AVAILABLE":
        raise HTTPException(status_code=400, detail="Phòng không khả dụng")

    if new.student_count > room["capacity"]:
        raise HTTPException(status_code=400, detail="Số lượng vượt quá sức chứa")

    for b in room_bookings:
        if b["room_id"] == new.room_id and b["date"] == new.date and b["slot"] == new.slot:
            raise HTTPException(status_code=400, detail="Phòng đã được đặt trong ca này")

    room_bookings.append(new.dict())
    return new

@app.get("/room-bookings")
def get_bookings():
    return room_bookings
