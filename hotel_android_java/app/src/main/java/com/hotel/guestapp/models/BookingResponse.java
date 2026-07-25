package com.hotel.guestapp.models;

public class BookingResponse {
    private boolean success;
    private String message;
    private int booking_id;

    public boolean isSuccess() { return success; }
    public String getMessage() { return message; }
    public int getBookingId() { return booking_id; }
}
