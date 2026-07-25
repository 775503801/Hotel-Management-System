package com.hotel.guestapp.fragments;

import android.os.Bundle;
import android.view.LayoutInflater;
import android.view.View;
import android.view.ViewGroup;
import android.widget.TextView;
import android.widget.Toast;
import androidx.annotation.NonNull;
import androidx.annotation.Nullable;
import androidx.fragment.app.Fragment;
import androidx.recyclerview.widget.LinearLayoutManager;
import androidx.recyclerview.widget.RecyclerView;
import com.hotel.guestapp.R;
import com.hotel.guestapp.adapters.RoomAdapter;
import com.hotel.guestapp.models.RoomResponse;
import com.hotel.guestapp.network.RetrofitClient;
import retrofit2.Call;
import retrofit2.Callback;
import retrofit2.Response;

public class HomeFragment extends Fragment {

    private RecyclerView rvRooms;
    private RoomAdapter adapter;
    private TextView tvWelcomeName;

    @Nullable
    @Override
    public View onCreateView(@NonNull LayoutInflater inflater, @Nullable ViewGroup container, @Nullable Bundle savedInstanceState) {
        View view = inflater.inflate(R.layout.fragment_home, container, false);

        tvWelcomeName = view.findViewById(R.id.tvWelcomeName);
        rvRooms = view.findViewById(R.id.rvRooms);
        rvRooms.setLayoutManager(new LinearLayoutManager(getContext()));

        loadRooms();
        return view;
    }

    private void loadRooms() {
        RetrofitClient.getApiService().getRooms().enqueue(new Callback<RoomResponse>() {
            @Override
            public void onResponse(Call<RoomResponse> call, Response<RoomResponse> response) {
                if (response.isSuccessful() && response.body() != null) {
                    adapter = new RoomAdapter(response.body().getRooms());
                    rvRooms.setAdapter(adapter);
                }
            }

            @Override
            public void onFailure(Call<RoomResponse> call, Throwable t) {}
        });
    }
}
