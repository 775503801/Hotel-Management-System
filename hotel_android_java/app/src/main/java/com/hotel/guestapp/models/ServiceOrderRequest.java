package com.hotel.guestapp.models;

public class ServiceOrderRequest {
    private String service_name;
    private double price;

    public ServiceOrderRequest(String service_name, double price) {
        this.service_name = service_name;
        this.price = price;
    }
}
