package com.hotel.guestapp.models;

public class RegisterRequest {
    private String full_name;
    private String email;
    private String phone;
    private String password;
    private String id_card;

    public RegisterRequest(String full_name, String email, String phone, String password, String id_card) {
        this.full_name = full_name;
        this.email = email;
        this.phone = phone;
        this.password = password;
        this.id_card = id_card;
    }
}
