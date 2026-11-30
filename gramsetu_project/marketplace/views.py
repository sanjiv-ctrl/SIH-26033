

# Create your views here.
from django.shortcuts import get_object_or_404, redirect, render
from .models import DirectOrder, ProduceListing


def dashboard(request):
  if ProduceListing.objects.count() == 0:
    ProduceListing.objects.create(
        farmer_name="Ramesh Kumar (Kaveri FPO)",
        fpo_location="Thanjavur",
        crop_name="Ponni Raw Rice",
        quantity_kg=500,
        farmer_price_per_kg=44,
        market_retail_price=62,
    )
    ProduceListing.objects.create(
        farmer_name="Sunita Devi (Nashik FPO Sahaayak)",
        fpo_location="Nashik",
        crop_name="Red Onions",
        quantity_kg=800,
        farmer_price_per_kg=28,
        market_retail_price=42,
    )
    ProduceListing.objects.create(
        farmer_name="Venkatesh Rao (Guntur FPO)",
        fpo_location="Guntur",
        crop_name="Fresh Tomatoes",
        quantity_kg=350,
        farmer_price_per_kg=22,
        market_retail_price=36,
    )

  if request.method == "POST" and "add_crop" in request.POST:
    ProduceListing.objects.create(
        farmer_name=request.POST.get("farmer_name"),
        fpo_location=request.POST.get("fpo_location"),
        crop_name=request.POST.get("crop_name"),
        quantity_kg=float(request.POST.get("quantity_kg")),
        farmer_price_per_kg=float(request.POST.get("farmer_price")),
        market_retail_price=float(request.POST.get("retail_price")),
    )
    return redirect("dashboard")

  if request.method == "POST" and "place_order" in request.POST:
    produce = get_object_or_404(ProduceListing, id=request.POST.get("crop_id"))
    qty = float(request.POST.get("ordered_kg"))
    if 0 < qty <= produce.quantity_kg:
      produce.quantity_kg -= qty
      produce.save()
      DirectOrder.objects.create(
          produce=produce,
          buyer_name=request.POST.get("buyer_name"),
          delivery_city=request.POST.get("delivery_city"),
          ordered_kg=qty,
          total_price=round(qty * produce.farmer_price_per_kg, 2),
      )
    return redirect("dashboard")

  listings = ProduceListing.objects.filter(quantity_kg__gt=0).order_by(
      "-created_at"
  )
  orders = DirectOrder.objects.all().order_by("-created_at")

  demand_forecasts = [
      {
          "crop": "Fresh Tomatoes",
          "trend": "+28% Demand Surge",
          "region": "Chennai / Hyderabad",
          "advice": "Optimal window to harvest & list directly",
      },
      {
          "crop": "Red Onions",
          "trend": "+15% Bulk Demand",
          "region": "Mumbai / Pune",
          "advice": "High hostel & restaurant bulk orders",
      },
      {
          "crop": "Ponni / Basmati Rice",
          "trend": "High Steady Demand",
          "region": "Pan-India",
          "advice": "Pool FPO trucks for 18% freight savings",
      },
  ]

  total_pooled_kg = sum(o.ordered_kg for o in orders)
  optimized_route = (
      " ➔ ".join(
          dict.fromkeys(
              [o.produce.fpo_location for o in orders]
              + [o.delivery_city for o in orders]
          )
      )
      if orders
      else "Awaiting direct orders to generate optimal shared truck route..."
  )

  context = {
      "listings": listings,
      "orders": orders,
      "demand_forecasts": demand_forecasts,
      "total_pooled_kg": total_pooled_kg,
      "optimized_route": optimized_route,
  }
  return render(request, "dashboard.html", context)
