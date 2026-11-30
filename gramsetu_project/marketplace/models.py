# Create your models here.
from django.db import models


class ProduceListing(models.Model):
  farmer_name = models.CharField(max_length=100)
  fpo_location = models.CharField(max_length=100)
  crop_name = models.CharField(max_length=100)
  quantity_kg = models.FloatField()
  farmer_price_per_kg = models.FloatField()
  market_retail_price = models.FloatField()
  created_at = models.DateTimeField(auto_now_add=True)

  @property
  def buyer_savings_percent(self):
    if self.market_retail_price > 0:
      return round(
          (
              (self.market_retail_price - self.farmer_price_per_kg)
              / self.market_retail_price
          )
          * 100,
          1,
      )
    return 0

  @property
  def extra_farmer_earning(self):
    traditional_farmgate = self.market_retail_price * 0.55
    return round(max(0, self.farmer_price_per_kg - traditional_farmgate), 2)

  def __str__(self):
    return f"{self.crop_name} - {self.farmer_name}"


class DirectOrder(models.Model):
  produce = models.ForeignKey(ProduceListing, on_delete=models.CASCADE)
  buyer_name = models.CharField(max_length=100)
  delivery_city = models.CharField(max_length=100)
  ordered_kg = models.FloatField()
  total_price = models.FloatField()
  logistics_status = models.CharField(
      max_length=50, default="Pooled for Shared Route"
  )
  created_at = models.DateTimeField(auto_now_add=True)
