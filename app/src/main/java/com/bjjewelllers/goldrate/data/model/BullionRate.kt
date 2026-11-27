package com.bjjewelllers.goldrate.data.model

enum class PriceDeltaDirection { UP, DOWN, FLAT }

data class GoldRateItem(
    val title: String,
    val purity: String,
    val unit: String,
    val priceInr: Double,
    val changeAmount: Double,
    val changePercent: Double,
    val isUp: Boolean,
    val highInr: Double = 0.0,
    val lowInr: Double = 0.0,
    val lastUpdated: String = "",
    val isLive: Boolean = false,
    val deltaDirection: PriceDeltaDirection = PriceDeltaDirection.FLAT,
    val lastPriceChangeEpoch: Long = 0L,
)

data class GlobalCommodity(
    val symbol: String,
    val name: String,
    val priceUsd: Double,
    val changeAmount: Double,
    val changePercent: Double,
    val highUsd: Double,
    val lowUsd: Double,
    val isUp: Boolean,
    val lastUpdated: String = "",
    val isLive: Boolean = false,
    val deltaDirection: PriceDeltaDirection = PriceDeltaDirection.FLAT,
    val lastPriceChangeEpoch: Long = 0L,
)

data class CityGoldRate(
    val cityName: String,
    val regionTag: String,
    val gold24kPrice: Double,
    val gold22kPrice: Double,
    val changeAmount: Double,
    val isUp: Boolean,
    val isLive: Boolean = false,
)

data class PriceAlert(
    val id: String,
    val metalName: String,
    val targetPrice: Double,
    val isAboveTrigger: Boolean,
    val isEnabled: Boolean,
    val createdAt: String,
)

data class PurchaseRecord(
    val invoiceNo: String,
    val date: String,
    val itemName: String,
    val weightGram: Double,
    val amountPaid: Double,
    val status: String,
)
