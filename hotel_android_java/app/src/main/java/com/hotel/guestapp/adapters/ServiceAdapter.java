package com.hotel.guestapp.adapters;

import android.view.LayoutInflater;
import android.view.View;
import android.view.ViewGroup;
import android.widget.ImageView;
import android.widget.TextView;
import android.widget.Toast;
import androidx.annotation.NonNull;
import androidx.recyclerview.widget.RecyclerView;
import com.hotel.guestapp.R;
import com.hotel.guestapp.models.HotelService;
import java.util.List;

public class ServiceAdapter extends RecyclerView.Adapter<ServiceAdapter.ServiceViewHolder> {

    private List<HotelService> serviceList;

    public ServiceAdapter(List<HotelService> serviceList) {
        this.serviceList = serviceList;
    }

    @NonNull
    @Override
    public ServiceViewHolder onCreateViewHolder(@NonNull ViewGroup parent, int viewType) {
        View view = LayoutInflater.from(parent.getContext()).inflate(R.layout.item_service, parent, false);
        return new ServiceViewHolder(view);
    }

    @Override
    public void onBindViewHolder(@NonNull ServiceViewHolder holder, int position) {
        HotelService service = serviceList.get(position);
        holder.tvName.setText(service.getName());
        holder.tvPrice.setText(String.format("%.0f ريال", service.getPrice()));
        holder.ivIcon.setImageResource(service.getIcon());

        holder.btnOrder.setOnClickListener(v -> {
            android.content.Context context = v.getContext();
            android.content.SharedPreferences prefs = context.getSharedPreferences("HotelPrefs", android.content.Context.MODE_PRIVATE);
            String token = prefs.getString("TOKEN", "");

            if (token.isEmpty()) {
                Toast.makeText(context, "الرجاء تسجيل الدخول أولاً", Toast.LENGTH_SHORT).show();
                return;
            }

            com.hotel.guestapp.models.ServiceOrderRequest request = new com.hotel.guestapp.models.ServiceOrderRequest(service.getName(), service.getPrice());
            String authHeader = "Bearer " + token;

            com.hotel.guestapp.network.RetrofitClient.getApiService().orderService(authHeader, request).enqueue(new retrofit2.Callback<com.hotel.guestapp.models.ServiceOrderResponse>() {
                @Override
                public void onResponse(retrofit2.Call<com.hotel.guestapp.models.ServiceOrderResponse> call, retrofit2.Response<com.hotel.guestapp.models.ServiceOrderResponse> response) {
                    if (response.isSuccessful() && response.body() != null) {
                        Toast.makeText(context, response.body().getMessage(), Toast.LENGTH_LONG).show();
                    } else {
                        Toast.makeText(context, "فشل إرسال الطلب - هل لديك حجز نشط؟", Toast.LENGTH_LONG).show();
                    }
                }

                @Override
                public void onFailure(retrofit2.Call<com.hotel.guestapp.models.ServiceOrderResponse> call, Throwable t) {
                    Toast.makeText(context, "خطأ في الاتصال: " + t.getMessage(), Toast.LENGTH_SHORT).show();
                }
            });
        });
    }

    @Override
    public int getItemCount() {
        return serviceList.size();
    }

    public static class ServiceViewHolder extends RecyclerView.ViewHolder {
        TextView tvName, tvPrice;
        ImageView ivIcon;
        View btnOrder;

        public ServiceViewHolder(@NonNull View itemView) {
            super(itemView);
            tvName = itemView.findViewById(R.id.tvServiceName);
            tvPrice = itemView.findViewById(R.id.tvServicePrice);
            ivIcon = itemView.findViewById(R.id.ivServiceIcon);
            btnOrder = itemView.findViewById(R.id.btnOrderService);
        }
    }
}
