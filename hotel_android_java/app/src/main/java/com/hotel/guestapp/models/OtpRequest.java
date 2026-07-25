package com.hotel.guestapp.models;

public class OtpRequest {
    private int customer_id;
    private String otp;

    public OtpRequest(int customer_id, String otp) {
        this.customer_id = customer_id;
        this.otp = otp;
    }
}
