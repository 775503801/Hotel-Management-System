package com.hotel.guestapp;

import android.content.Intent;
import android.os.Bundle;
import android.view.View;
import android.widget.Button;
import android.widget.ImageView;
import android.widget.TextView;
import androidx.appcompat.app.AppCompatActivity;

public class IntroActivity extends AppCompatActivity {
 
    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_intro);

        // إعداد أيقونات الخدمات الفاخرة
        setupServiceItem(findViewById(R.id.lux_service1), android.R.drawable.ic_lock_idle_lock, "دخول آمن");
        setupServiceItem(findViewById(R.id.lux_service2), android.R.drawable.ic_menu_today, "حجز ذكي");
        setupServiceItem(findViewById(R.id.lux_service3), android.R.drawable.ic_menu_compass, "إرشاد رقمي");

        Button btnStartNow = findViewById(R.id.btnStartNow);
        btnStartNow.setOnClickListener(v -> {
            Intent intent = new Intent(IntroActivity.this, MainActivity.class);
            startActivity(intent);
        });
    }
 
    private void setupServiceItem(View view, int iconRes, String label) {
        ImageView icon = view.findViewById(R.id.ivServiceIcon);
        TextView text = view.findViewById(R.id.tvServiceLabel);
        icon.setImageResource(iconRes);
        text.setText(label);
    }
}
