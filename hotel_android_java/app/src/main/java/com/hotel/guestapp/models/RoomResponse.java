package com.hotel.guestapp.models;

import java.util.List;

public class RoomResponse {
    private List<Room> rooms;

    public List<Room> getRooms() { return rooms; }

    public static class Room {
        private int id;
        private String number;
        private String type;
        private double price;
        private int beds;
        private List<String> features;

        public int getId() { return id; }
        public String getNumber() { return number; }
        public String getType() { return type; }
        public double getPrice() { return price; }
        public int getBeds() { return beds; }
        public List<String> getFeatures() { return features; }
    }
}
