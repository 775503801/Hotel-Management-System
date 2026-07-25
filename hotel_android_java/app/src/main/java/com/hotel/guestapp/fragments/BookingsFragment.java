package com.hotel.guestapp.fragments;

import android.content.Context;
import android.content.SharedPreferences;
import android.os.Bundle;
import android.view.LayoutInflater;
import android.view.View;
import android.view.ViewGroup;
import android.widget.Toast;
import androidx.annotation.NonNull;
import androidx.annotation.Nullable;
import androidx.fragment.app.Fragment;
import androidx.recyclerview.widget.LinearLayoutManager;
import androidx.recyclerview.widget.RecyclerView;
import com.hotel.guestapp.R;
import com.hotel.guestapp.adapters.BookingAdapter;
import com.hotel.guestapp.models.MyBookingsResponse;
import com.hotel.guestapp.network.RetrofitClient;
import retrofit2.Call;
import retrofit2.Callback;
import retrofit2.Response;

public class BookingsFragment extends Fragment {

    private RecyclerView rvBookings;
    private BookingAdapter adapter;

    @Nullable
    @Override
    public View onCreateView(@NonNull LayoutInflater inflater, @Nullable ViewGroup container, @Nullable Bundle savedInstanceState) {
        View view = inflater.inflate(R.layout.fragment_bookings, container, false);

        rvBookings = view.findViewById(R.id.rvMyBookings);
        rvBookings.setLayoutManager(new LinearLayoutManager(getContext()));

        loadMyBookings();
        return view;
    }

    public void loadMyBookings() {
        SharedPreferences prefs = getActivity().getSharedPreferences("HotelPrefs", Context.MODE_PRIVATE);
        String token = prefs.getString("TOKEN", "");

        if (token.isEmpty()) return;

        String authHeader = "Bearer " + token;
        RetrofitClient.getApiService().getMyBookings(authHeader).enqueue(new Callback<MyBookingsResponse>() {
            @Override
            public void onResponse(Call<MyBookingsResponse> call, Response<MyBookingsResponse> response) {
                if (response.isSuccessful() && response.body() != null) {
                    adapter = new BookingAdapter(response.body().getBookings());
                    rvBookings.setAdapter(adapter);
                }
            }

            @Override
            public void onFailure(Call<MyBookingsResponse> call, Throwable t) {}
        });
    }
}
