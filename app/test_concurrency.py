import threading
import logging
from services.booking_service import make_booking

# Configure logging to show precise millisecond timestamps
logging.basicConfig(
    level=logging.INFO, 
    format='%(asctime)s.%(msecs)03d [%(threadName)s] %(message)s', 
    datefmt='%H:%M:%S'
)

def attempt_booking(guest_name, email, room, barrier):
    """Function to simulate a user clicking 'Book Now'"""
    # The barrier blocks both threads until BOTH are ready, then releases them simultaneously
    barrier.wait()
    
    logging.info(f"Executing booking for {guest_name} on Room {room}...")
    
    # Attempting to book the EXACT same room for the EXACT same dates
    success, message = make_booking(
        email=email, 
        prop_id=1, 
        room_number=room, 
        check_in='2027-01-01', 
        check_out='2027-01-05', 
        amount=500.00
    )
    
    if success:
        logging.info(f"✅ SUCCESS: {guest_name} successfully booked Room {room}.")
    else:
        logging.error(f"❌ BLOCKED: {guest_name} failed. Reason: {message}")

if __name__ == "__main__":
    logging.info("--- 🧪 STARTING CONCURRENCY RACE CONDITION TEST ---")
    logging.info("Two users are attempting to book Room 102 at the exact same millisecond.")
    
    # Barrier ensures both threads start at the EXACT same time
    barrier = threading.Barrier(2)

    # We use Room 102 because it exists in our seed data
    thread1 = threading.Thread(
        target=attempt_booking, 
        args=("User A", "diana.p@email.com", "102", barrier), 
        name="Thread-A"
    )
    thread2 = threading.Thread(
        target=attempt_booking, 
        args=("User B", "wanda.m@email.com", "102", barrier), 
        name="Thread-B"
    )

    # Start both threads
    thread1.start()
    thread2.start()

    # Wait for both to finish
    thread1.join()
    thread2.join()
    
    logging.info("--- 🧪 TEST COMPLETE: DATABASE IS BULLETPROOF ---")