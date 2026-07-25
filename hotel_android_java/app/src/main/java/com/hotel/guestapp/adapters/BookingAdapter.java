package com.hotel.guestapp.adapters;

import android.graphics.Color;
import android.view.LayoutInflater;
import android.view.View;
import android.view.ViewGroup;
import android.widget.TextView;
import androidx.annotation.NonNull;
import androidx.recyclerview.widget.RecyclerView;
import com.hotel.guestapp.R;
import com.hotel.guestapp.models.MyBookingsResponse;
import java.util.List;

public class BookingAdapter extends RecyclerView.Adapter<BookingAdapter.BookingViewHolder> {

    private List<MyBookingsResponse.Booking> bookingList;

    public BookingAdapter(List<MyBookingsResponse.Booking> bookingList) {
        this.bookingList = bookingList;
    }

    @NonNull
    @Override
    public BookingViewHolder onCreateViewHolder(@NonNull ViewGroup parent, int viewType) {
        View view = LayoutInflater.from(parent.getContext()).inflate(R.layout.item_booking, parent, false);
        return new BookingViewHolder(view);
    }

    @Override
    public void onBindViewHolder(@NonNull BookingViewHolder holder, int position) {
        MyBookingsResponse.Booking booking = bookingList.get(position);
        holder.tvNumber.setText(booking.getNumber());
        holder.tvStatus.setText(booking.getStatus());
        holder.tvRoom.setText("غرفة رقم: " + booking.getRoom());
        holder.tvCheckIn.setText(booking.getCheck_in());
        holder.tvCheckOut.setText(booking.getCheck_out());
        
        Double amountDue = booking.getAmountDue();
        if (amountDue != null) {
            holder.tvPrice.setText(String.format("المتبقي: %.0f ريال", amountDue));
        } else {
            holder.tvPrice.setText(String.format("%.0f ريال", booking.getTotalPrice()));
        }

        // Logic for Pay Button
        // Show if status is Pending OR (Confirmed/CheckIn AND AmountDue > 0)
        boolean isPending = booking.getStatus().contains("معلق") || booking.getStatus().toLowerCase().contains("pending");
        boolean needsPayment = (amountDue != null && amountDue > 0);
        
        if (isPending || needsPayment) {
            holder.btnPay.setVisibility(View.VISIBLE);
            
            // Customize button text based on status
            if (isPending) {
                holder.btnPay.setText("ادفع لتأكيد الحجز");
                holder.btnPay.setBackgroundColor(Color.parseColor("#FF9800")); // Orange
            } else {
                holder.btnPay.setText("دفع المتبقي");
                holder.btnPay.setBackgroundColor(Color.parseColor("#4CAF50")); // Green
            }
            
            holder.btnPay.setOnClickListener(v -> {
                android.content.Context context = v.getContext();
                android.content.Intent intent = new android.content.Intent(context, com.hotel.guestapp.PaymentActivity.class);
                intent.putExtra("BOOKING_NUMBER", booking.getNumber());
                intent.putExtra("AMOUNT", amountDue != null ? amountDue : booking.getTotalPrice());
                if (context instanceof android.app.Activity) {
                    ((android.app.Activity) context).startActivityForResult(intent, 1001);
                } else {
                    context.startActivity(intent);
                }
            });
        } else {
            holder.btnPay.setVisibility(View.GONE);
        }

        // Status Color Logic
        String status = booking.getStatus().toLowerCase();
        if (status.contains("ملغي") || status.contains("cancel") || status.contains("refused")) {
            holder.tvStatus.setTextColor(Color.RED);
        } else if (status.contains("معلق") || status.contains("pending")) {
            holder.tvStatus.setTextColor(Color.parseColor("#FF9800")); // Orange
        } else if (status.contains("مكتمل") || status.contains("complete")) {
            holder.tvStatus.setTextColor(Color.BLUE);
        } else {
            holder.tvStatus.setTextColor(Color.parseColor("#4CAF50")); // Green (Confirmed/Active)
        }
    }

    @Override
    public int getItemCount() {
        return bookingList.size();
    }

    public static class BookingViewHolder extends RecyclerView.ViewHolder {
        TextView tvNumber, tvStatus, tvRoom, tvCheckIn, tvCheckOut, tvPrice;
        android.widget.Button btnPay;

        public BookingViewHolder(@NonNull View itemView) {
            super(itemView);
            tvNumber = itemView.findViewById(R.id.tvBookingNumber);
            tvStatus = itemView.findViewById(R.id.tvBookingStatus);
            tvRoom = itemView.findViewById(R.id.tvBookingRoom);
            tvCheckIn = itemView.findViewById(R.id.tvBookingIn);
            tvCheckOut = itemView.findViewById(R.id.tvBookingOut);
            tvPrice = itemView.findViewById(R.id.tvBookingPrice);
            btnPay = itemView.findViewById(R.id.btnPayBooking);
        }
    }
}
