package com.hotel.guestapp.models;

public class BankPayRequest {
    public String account_number;
    public double amount;
    public String booking_number;
    public int pending_id;
    public String otp;

    public BankPayRequest(String account_number, double amount, String booking_number) {
        this.account_number = account_number;
        this.amount = amount;
        this.booking_number = booking_number;
    }

    public BankPayRequest(int pending_id, String otp) {
        this.pending_id = pending_id;
        this.otp = otp;
    }
}
