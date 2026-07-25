package com.hotel.guestapp.models;

public class BookingRequest {
    private int room_id;
    private String check_in;
    private String check_out;

    public BookingRequest(int room_id, String check_in, String check_out) {
        this.room_id = room_id;
        this.check_in = check_in;
        this.check_out = check_out;
    }
}
