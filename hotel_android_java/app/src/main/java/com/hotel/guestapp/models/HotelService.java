package com.hotel.guestapp.models;

public class HotelService {
    private String name;
    private double price;
    private int icon;

    public HotelService(String name, double price, int icon) {
        this.name = name;
        this.price = price;
        this.icon = icon;
    }

    public String getName() { return name; }
    public double getPrice() { return price; }
    public int getIcon() { return icon; }
}
