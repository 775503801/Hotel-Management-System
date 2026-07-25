package com.hotel.guestapp.fragments;

import android.content.Context;
import android.content.SharedPreferences;
import android.graphics.Bitmap;
import android.graphics.Color;
import android.os.Bundle;
import android.view.LayoutInflater;
import android.view.View;
import android.view.ViewGroup;
import android.widget.ImageView;
import android.widget.TextView;
import android.widget.Toast;
import androidx.annotation.NonNull;
import androidx.annotation.Nullable;
import androidx.fragment.app.Fragment;
import com.google.zxing.BarcodeFormat;
import com.google.zxing.WriterException;
import com.google.zxing.common.BitMatrix;
import com.google.zxing.qrcode.QRCodeWriter;
import com.hotel.guestapp.R;
import com.hotel.guestapp.models.MyBookingsResponse;
import com.hotel.guestapp.network.RetrofitClient;
import retrofit2.Call;
import retrofit2.Callback;
import retrofit2.Response;

public class KeyFragment extends Fragment {

    private ImageView ivQRCode;
    private TextView tvKeyRoomNumber;

    @Nullable
    @Override
    public View onCreateView(@NonNull LayoutInflater inflater, @Nullable ViewGroup container, @Nullable Bundle savedInstanceState) {
        View view = inflater.inflate(R.layout.fragment_key, container, false);

        ivQRCode = view.findViewById(R.id.ivQRCode);
        tvKeyRoomNumber = view.findViewById(R.id.tvKeyRoomNumber);

        view.findViewById(R.id.btnOpenDoor).setOnClickListener(v -> {
            Toast.makeText(getContext(), "جاري مسح الرمز... تم فتح الباب! 🔑", Toast.LENGTH_LONG).show();
        });

        loadActiveBookingKey();

        return view;
    }

    private void loadActiveBookingKey() {
        SharedPreferences prefs = getActivity().getSharedPreferences("HotelPrefs", Context.MODE_PRIVATE);
        String token = prefs.getString("TOKEN", "");

        if (token.isEmpty()) return;

        String authHeader = "Bearer " + token;
        RetrofitClient.getApiService().getMyBookings(authHeader).enqueue(new Callback<MyBookingsResponse>() {
            @Override
            public void onResponse(Call<MyBookingsResponse> call, Response<MyBookingsResponse> response) {
                if (response.isSuccessful() && response.body() != null && !response.body().getBookings().isEmpty()) {
                    // نأخذ آخر حجز (الأحدث)
                    MyBookingsResponse.Booking latest = response.body().getBookings().get(0);
                    tvKeyRoomNumber.setText("غرفة " + latest.getRoom());
                    generateQRCode(latest.getNumber());
                } else {
                    tvKeyRoomNumber.setText("لا يوجد حجز نشط");
                }
            }

            @Override
            public void onFailure(Call<MyBookingsResponse> call, Throwable t) {
                Toast.makeText(getContext(), "فشل جلب بيانات المفتاح", Toast.LENGTH_SHORT).show();
            }
        });
    }

    private void generateQRCode(String text) {
        QRCodeWriter writer = new QRCodeWriter();
        try {
            BitMatrix bitMatrix = writer.encode(text, BarcodeFormat.QR_CODE, 512, 512);
            int width = bitMatrix.getWidth();
            int height = bitMatrix.getHeight();
            Bitmap bmp = Bitmap.createBitmap(width, height, Bitmap.Config.RGB_565);
            for (int x = 0; x < width; x++) {
                for (int y = 0; y < height; y++) {
                    bmp.setPixel(x, y, bitMatrix.get(x, y) ? Color.BLACK : Color.WHITE);
                }
            }
            ivQRCode.setImageBitmap(bmp);
        } catch (WriterException e) {
            e.printStackTrace();
        }
    }
}
