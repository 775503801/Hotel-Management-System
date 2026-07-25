package com.hotel.guestapp.models;

import java.util.List;

public class MyBookingsResponse {
    private List<Booking> bookings;

    public List<Booking> getBookings() { return bookings; }

    public static class Booking {
        private int id;
        private String number;
        private String status;
        private String room;
        private String check_in;
        private String check_out;
        private double total_price;
        private Double amount_due;

        public int getId() { return id; }
        public String getNumber() { return number; }
        public String getStatus() { return status; }
        public String getRoom() { return room; }
        public String getCheck_in() { return check_in; }
        public String getCheck_out() { return check_out; }
        public double getTotalPrice() { return total_price; }
        public Double getAmountDue() { return amount_due; }
    }
}
