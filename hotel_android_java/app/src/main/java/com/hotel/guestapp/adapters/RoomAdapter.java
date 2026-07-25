package com.hotel.guestapp.adapters;

import android.view.LayoutInflater;
import android.view.View;
import android.view.ViewGroup;
import android.widget.TextView;
import androidx.annotation.NonNull;
import androidx.recyclerview.widget.RecyclerView;
import com.hotel.guestapp.R;
import com.hotel.guestapp.models.RoomResponse;
import java.util.List;

public class RoomAdapter extends RecyclerView.Adapter<RoomAdapter.RoomViewHolder> {

    private List<RoomResponse.Room> roomList;

    public RoomAdapter(List<RoomResponse.Room> roomList) {
        this.roomList = roomList;
    }

    @NonNull
    @Override
    public RoomViewHolder onCreateViewHolder(@NonNull ViewGroup parent, int viewType) {
        View view = LayoutInflater.from(parent.getContext()).inflate(R.layout.item_room, parent, false);
        return new RoomViewHolder(view);
    }

    @Override
    public void onBindViewHolder(@NonNull RoomViewHolder holder, int position) {
        RoomResponse.Room room = roomList.get(position);
        holder.tvRoomType.setText(room.getType());
        holder.tvPriceBadge.setText(String.format("%.0f ريال / ليلة", room.getPrice()));
        holder.tvRoomDetails.setText(String.format("%d أسرة • رقم الغرفة %s", room.getBeds(), room.getNumber()));
        
        // تعيين صور حقيقية بناءً على نوع الغرفة
        String type = room.getType().toLowerCase();
        if (type.contains("فردية") || type.contains("single")) {
            holder.ivRoomImage.setImageResource(R.drawable.room_single);
        } else if (type.contains("مزدوجة") || type.contains("double")) {
            holder.ivRoomImage.setImageResource(R.drawable.room_double);
        } else if (type.contains("جناح") || type.contains("suite")) {
            holder.ivRoomImage.setImageResource(R.drawable.room_suite);
        } else {
            holder.ivRoomImage.setImageResource(R.drawable.room_single);
        }

        holder.itemView.findViewById(R.id.btnBookNow).setOnClickListener(v -> {
            android.content.Context context = v.getContext();
            android.content.Intent intent = new android.content.Intent(context, com.hotel.guestapp.RoomDetailActivity.class);
            intent.putExtra("ROOM_ID", room.getId());
            intent.putExtra("ROOM_TYPE", room.getType());
            intent.putExtra("ROOM_PRICE", String.format("%.0f ريال / ليلة", room.getPrice()));
            intent.putExtra("ROOM_BEDS", room.getBeds());
            context.startActivity(intent);
        });
    }

    @Override
    public int getItemCount() {
        return roomList.size();
    }

    public static class RoomViewHolder extends RecyclerView.ViewHolder {
        TextView tvRoomType, tvPriceBadge, tvRoomDetails;
        android.widget.ImageView ivRoomImage;

        public RoomViewHolder(@NonNull View itemView) {
            super(itemView);
            tvRoomType = itemView.findViewById(R.id.tvRoomType);
            tvPriceBadge = itemView.findViewById(R.id.tvPriceBadge);
            tvRoomDetails = itemView.findViewById(R.id.tvRoomDetails);
            ivRoomImage = itemView.findViewById(R.id.ivRoomImage);
        }
    }
}
