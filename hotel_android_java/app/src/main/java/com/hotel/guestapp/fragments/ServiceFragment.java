package com.hotel.guestapp.fragments;

import android.os.Bundle;
import android.view.LayoutInflater;
import android.view.View;
import android.view.ViewGroup;
import androidx.annotation.NonNull;
import androidx.annotation.Nullable;
import androidx.fragment.app.Fragment;
import androidx.recyclerview.widget.LinearLayoutManager;
import androidx.recyclerview.widget.RecyclerView;
import com.hotel.guestapp.R;
import com.hotel.guestapp.adapters.ServiceAdapter;
import com.hotel.guestapp.models.HotelService;
import java.util.ArrayList;
import java.util.List;

public class ServiceFragment extends Fragment {

    @Nullable
    @Override
    public View onCreateView(@NonNull LayoutInflater inflater, @Nullable ViewGroup container, @Nullable Bundle savedInstanceState) {
        View view = inflater.inflate(R.layout.fragment_service, container, false);

        RecyclerView rvServices = view.findViewById(R.id.rvServices);
        rvServices.setLayoutManager(new LinearLayoutManager(getContext()));

        List<HotelService> services = new ArrayList<>();
        services.add(new HotelService("وجبة إفطار ملكي", 50, android.R.drawable.ic_menu_today));
        services.add(new HotelService("سلة فواكه طازجة", 35, android.R.drawable.ic_menu_gallery));
        services.add(new HotelService("تنظيف الغرفة الفوري", 0, android.R.drawable.ic_menu_delete));
        services.add(new HotelService("خدمة غسيل وكي", 25, android.R.drawable.ic_menu_manage));
        services.add(new HotelService("عشاء رومانسي بالجناح", 120, android.R.drawable.ic_menu_view));

        rvServices.setAdapter(new ServiceAdapter(services));

        return view;
    }
}
