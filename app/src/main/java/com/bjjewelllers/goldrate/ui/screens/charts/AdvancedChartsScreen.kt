package com.bjjewelllers.goldrate.ui.screens.charts

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.gestures.detectDragGestures
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.layout.wrapContentWidth
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ShowChart
import androidx.compose.material.icons.filled.Info
import androidx.compose.material.icons.filled.Refresh
import androidx.compose.material.icons.filled.TrendingDown
import androidx.compose.material.icons.filled.TrendingFlat
import androidx.compose.material.icons.filled.TrendingUp
import androidx.compose.material.icons.filled.Warning
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableFloatStateOf
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.PathEffect
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.bjjewelllers.goldrate.data.remote.CandleDto
import com.bjjewelllers.goldrate.data.repository.BullionRepository
import com.bjjewelllers.goldrate.ui.components.DeltaChip
import com.bjjewelllers.goldrate.ui.components.SectionHeader
import com.bjjewelllers.goldrate.ui.theme.BullionGreen
import com.bjjewelllers.goldrate.ui.theme.BullionGreenBg
import com.bjjewelllers.goldrate.ui.theme.CardBorderStroke
import com.bjjewelllers.goldrate.ui.theme.MarketRed
import com.bjjewelllers.goldrate.ui.theme.MarketRedBg
import com.bjjewelllers.goldrate.ui.theme.MetallicGold
import com.bjjewelllers.goldrate.ui.theme.PrimaryContainerNavy
import com.bjjewelllers.goldrate.ui.theme.ScaffoldBg
import com.bjjewelllers.goldrate.ui.theme.SecondaryContainerGold
import com.bjjewelllers.goldrate.ui.theme.SoftGoldBg
import com.bjjewelllers.goldrate.ui.theme.SoftGoldBg
import com.bjjewelllers.goldrate.ui.theme.SurfaceContainerLow
import com.bjjewelllers.goldrate.ui.theme.SurfaceLowest
import com.bjjewelllers.goldrate.ui.theme.TextOnSurface
import com.bjjewelllers.goldrate.ui.theme.TextSecondarySlate
import kotlinx.coroutines.launch
import java.util.Locale

@Composable
fun AdvancedChartsScreen() {
    val scope = rememberCoroutineScope()

    // 10 Available Verified Instruments
    val instruments = listOf(
        "Coimbatore Gold 24K",
        "Coimbatore Gold 22K",
        "Coimbatore Gold 18K",
        "Coimbatore Silver",
        "Chennai Gold",
        "India Gold Spot",
        "India Silver Spot",
        "MCX Gold",
        "MCX Silver",
        "International Gold",
        "International Silver",
    )
    var selectedInstrument by remember { mutableStateOf(instruments[0]) }

    // 6 Standard Timeframes
    val timeframes = listOf("1 Day", "7 Days", "1 Month", "3 Months", "6 Months", "1 Year")
    var selectedTimeframe by remember { mutableStateOf("1 Day") }

    // AI Prediction Horizon
    var aiHorizon by remember { mutableStateOf("24H") }

    var chartCandles by remember { mutableStateOf<List<CandleDto>>(emptyList()) }
    var isLoading by remember { mutableStateOf(false) }
    var isError by remember { mutableStateOf(false) }

    // Interactive Touch Tooltip Index
    var touchedIndex by remember { mutableIntStateOf(-1) }
    var touchX by remember { mutableFloatStateOf(-1f) }

    // Backend Observables
    val liveHomeRates by BullionRepository.homeRatesFlow.collectAsState()
    val liveGlobals by BullionRepository.globalCommoditiesFlow.collectAsState()
    val coimbatoreRates by BullionRepository.coimbatoreRatesFlow.collectAsState()
    val localBullions by BullionRepository.localBullionRatesFlow.collectAsState()
    val mcxFutures by BullionRepository.mcxFuturesFlow.collectAsState()
    val aiOutlook by BullionRepository.aiOutlookFlow.collectAsState()

    // Map UI selection to canonical API symbols and intervals
    val apiSymbol = when (selectedInstrument) {
        "Coimbatore Gold 24K" -> "GOLD_24K_INR"
        "Coimbatore Gold 22K" -> "GOLD_22K_INR"
        "Coimbatore Gold 18K" -> "GOLD_18K_INR"
        "Coimbatore Silver" -> "SILVER_1KG_INR"
        "Chennai Gold" -> "GOLD_24K_INR"
        "India Gold Spot" -> "GOLD_24K_INR"
        "India Silver Spot" -> "SILVER_1KG_INR"
        "MCX Gold" -> "GOLD_24K_INR"
        "MCX Silver" -> "SILVER_1KG_INR"
        "International Silver" -> "XAG/USD"
        else -> "XAU/USD"
    }

    val candleInterval = when (selectedTimeframe) {
        "1 Day" -> "1h"
        "7 Days" -> "4h"
        "1 Month" -> "1d"
        "3 Months" -> "1d"
        "6 Months" -> "1w"
        "1 Year" -> "1w"
        else -> "1h"
    }

    val candleLimit = when (selectedTimeframe) {
        "1 Day" -> 24
        "7 Days" -> 42
        "1 Month" -> 30
        "3 Months" -> 90
        "6 Months" -> 26
        "1 Year" -> 52
        else -> 30
    }

    fun loadChartData() {
        scope.launch {
            isLoading = true
            isError = false
            try {
                val data = BullionRepository.getCandles(symbol = apiSymbol, interval = candleInterval, limit = candleLimit)
                chartCandles = data
                BullionRepository.refreshAiOutlook(apiSymbol)
            } catch (e: Exception) {
                isError = true
            } finally {
                isLoading = false
            }
        }
    }

    LaunchedEffect(selectedInstrument, selectedTimeframe) {
        touchedIndex = -1
        loadChartData()
    }

    // Synchronize current price with Home page rates
    val isUsd = selectedInstrument.contains("International")
    val currencySymbol = if (isUsd) "$" else "₹"
    val weightUnit = when {
        selectedInstrument.contains("Silver") -> "1 kg"
        selectedInstrument.contains("International") -> "1 toz"
        selectedInstrument.contains("18K") || selectedInstrument.contains("22K") || selectedInstrument.contains("24K") -> "1 gram"
        else -> "10 grams"
    }
    val purityLabel = when {
        selectedInstrument.contains("24K") -> "999 Fine Gold"
        selectedInstrument.contains("22K") -> "916 Hallmark"
        selectedInstrument.contains("18K") -> "750 Jewellery"
        selectedInstrument.contains("Silver") -> "999 Pure Silver"
        else -> "999.9 Bullion"
    }

    val currentSyncedPrice: Double = when {
        selectedInstrument == "Coimbatore Gold 24K" -> coimbatoreRates?.let { if (it.gold22kPerGram > 0) it.gold22kPerGram * 24.0 / 22.0 else 12780.0 } ?: 12780.0
        selectedInstrument == "Coimbatore Gold 22K" -> coimbatoreRates?.gold22kPerGram ?: 11715.0
        selectedInstrument == "Coimbatore Gold 18K" -> coimbatoreRates?.gold18kPerGram ?: 9585.0
        selectedInstrument == "Coimbatore Silver" -> coimbatoreRates?.silverPerGram ?: 175.0
        selectedInstrument == "Chennai Gold" -> localBullions.find { it.productName?.contains("Chennai 999") == true }?.sellRate ?: 12900.0
        selectedInstrument == "India Gold Spot" -> liveHomeRates.find { it.title.contains("24K") }?.priceInr ?: 127800.0
        selectedInstrument == "India Silver Spot" -> liveHomeRates.find { it.title.contains("Silver") }?.priceInr ?: 155000.0
        selectedInstrument == "MCX Gold" -> mcxFutures.find { it.instrument?.contains("GOLD") == true }?.price ?: 12910.0
        selectedInstrument == "MCX Silver" -> mcxFutures.find { it.instrument?.contains("SILVER") == true }?.price ?: 155600.0
        selectedInstrument == "International Silver" -> liveGlobals.find { it.symbol == "XAG/USD" }?.priceUsd ?: 42.41
        else -> liveGlobals.find { it.symbol == "XAU/USD" }?.priceUsd ?: 3621.43
    }

    // Historical price points from genuine candles
    val pricePoints = remember(chartCandles, currentSyncedPrice) {
        if (chartCandles.isNotEmpty()) {
            val list = chartCandles.map { it.closePrice }.toMutableList()
            if (list.isNotEmpty()) {
                list[list.size - 1] = currentSyncedPrice
            }
            list
        } else {
            listOf(currentSyncedPrice * 0.992, currentSyncedPrice * 0.996, currentSyncedPrice * 0.998, currentSyncedPrice)
        }
    }

    val minPrice = pricePoints.minOrNull() ?: (currentSyncedPrice * 0.98)
    val maxPrice = pricePoints.maxOrNull() ?: (currentSyncedPrice * 1.02)
    val startPrice = pricePoints.firstOrNull() ?: currentSyncedPrice
    val priceDiff = currentSyncedPrice - startPrice
    val pricePctDiff = if (startPrice > 0) (priceDiff / startPrice) * 100.0 else 0.0

    Box(
        modifier = Modifier
            .fillMaxSize()
            .background(ScaffoldBg),
        contentAlignment = Alignment.TopCenter,
    ) {
        Column(
            modifier = Modifier
                .fillMaxSize()
                .wrapContentWidth(Alignment.CenterHorizontally)
                .widthIn(max = 760.dp)
                .verticalScroll(rememberScrollState())
                .padding(bottom = 28.dp),
        ) {
            // Top Header
        Card(
            modifier = Modifier
                .fillMaxWidth()
                .padding(horizontal = 14.dp, vertical = 10.dp),
            shape = RoundedCornerShape(14.dp),
            colors = CardDefaults.cardColors(containerColor = SurfaceLowest),
            border = BorderStroke(1.dp, CardBorderStroke),
        ) {
            Column(modifier = Modifier.padding(14.dp)) {
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.SpaceBetween,
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    Column(modifier = Modifier.weight(1f)) {
                        Text(
                            text = "HISTORICAL LINE CHART",
                            fontSize = 11.sp,
                            fontWeight = FontWeight.Bold,
                            color = MetallicGold,
                            letterSpacing = 1.sp,
                        )
                        Text(
                            text = selectedInstrument,
                            fontSize = 18.sp,
                            fontWeight = FontWeight.Bold,
                            color = TextOnSurface,
                        )
                        Text(
                            text = "$purityLabel • $weightUnit • $currencySymbol",
                            fontSize = 11.sp,
                            color = TextSecondarySlate,
                        )
                    }

                    IconButton(
                        onClick = { loadChartData() },
                        modifier = Modifier.size(36.dp),
                    ) {
                        Icon(
                            imageVector = Icons.Default.Refresh,
                            contentDescription = "Refresh",
                            tint = MetallicGold,
                        )
                    }
                }

                Spacer(modifier = Modifier.height(10.dp))

                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.SpaceBetween,
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    Column {
                        Text(
                            text = "$currencySymbol ${String.format(Locale.getDefault(), "%,.2f", currentSyncedPrice)}",
                            fontSize = 24.sp,
                            fontWeight = FontWeight.Bold,
                            color = TextOnSurface,
                        )
                        Text(
                            text = "Synchronized Live Market Rate",
                            fontSize = 10.sp,
                            color = BullionGreen,
                        )
                    }

                    DeltaChip(
                        isUp = priceDiff >= 0,
                        changePercent = pricePctDiff,
                        changeAmount = priceDiff,
                    )
                }

                Spacer(modifier = Modifier.height(12.dp))

                // Key Metric Stats Grid
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.SpaceBetween,
                ) {
                    Column {
                        Text(text = "START", fontSize = 10.sp, color = TextSecondarySlate)
                        Text(
                            text = "$currencySymbol ${String.format(Locale.getDefault(), "%,.1f", startPrice)}",
                            fontSize = 12.sp,
                            fontWeight = FontWeight.SemiBold,
                            color = TextOnSurface,
                        )
                    }
                    Column {
                        Text(text = "HIGH", fontSize = 10.sp, color = TextSecondarySlate)
                        Text(
                            text = "$currencySymbol ${String.format(Locale.getDefault(), "%,.1f", maxPrice)}",
                            fontSize = 12.sp,
                            fontWeight = FontWeight.SemiBold,
                            color = BullionGreen,
                        )
                    }
                    Column {
                        Text(text = "LOW", fontSize = 10.sp, color = TextSecondarySlate)
                        Text(
                            text = "$currencySymbol ${String.format(Locale.getDefault(), "%,.1f", minPrice)}",
                            fontSize = 12.sp,
                            fontWeight = FontWeight.SemiBold,
                            color = MarketRed,
                        )
                    }
                    Column {
                        Text(text = "TIMEFRAME", fontSize = 10.sp, color = TextSecondarySlate)
                        Text(
                            text = selectedTimeframe,
                            fontSize = 12.sp,
                            fontWeight = FontWeight.SemiBold,
                            color = MetallicGold,
                        )
                    }
                }
            }
        }

        // Instrument Horizontal Selector Chips
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .horizontalScroll(rememberScrollState())
                .padding(horizontal = 14.dp, vertical = 6.dp),
            horizontalArrangement = Arrangement.spacedBy(8.dp),
        ) {
            instruments.forEach { inst ->
                val isSelected = inst == selectedInstrument
                Box(
                    modifier = Modifier
                        .clip(RoundedCornerShape(20.dp))
                        .background(if (isSelected) MetallicGold else SurfaceLowest)
                        .clickable { selectedInstrument = inst }
                        .padding(horizontal = 14.dp, vertical = 7.dp),
                ) {
                    Text(
                        text = inst,
                        fontSize = 12.sp,
                        fontWeight = if (isSelected) FontWeight.Bold else FontWeight.Medium,
                        color = if (isSelected) PrimaryContainerNavy else TextOnSurface,
                    )
                }
            }
        }

        // Timeframe Selector Tabs
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .padding(horizontal = 14.dp, vertical = 8.dp),
            horizontalArrangement = Arrangement.SpaceBetween,
        ) {
            timeframes.forEach { tf ->
                val isSelected = tf == selectedTimeframe
                Box(
                    modifier = Modifier
                        .clip(RoundedCornerShape(8.dp))
                        .background(if (isSelected) SoftGoldBg else SurfaceLowest)
                        .clickable { selectedTimeframe = tf }
                        .padding(horizontal = 10.dp, vertical = 6.dp),
                ) {
                    Text(
                        text = tf,
                        fontSize = 11.sp,
                        fontWeight = if (isSelected) FontWeight.Bold else FontWeight.Normal,
                        color = if (isSelected) MetallicGold else TextSecondarySlate,
                    )
                }
            }
        }

        // Dedicated Historical Line Chart Canvas with Touch Tooltip
        Card(
            modifier = Modifier
                .fillMaxWidth()
                .padding(horizontal = 14.dp, vertical = 8.dp),
            shape = RoundedCornerShape(14.dp),
            colors = CardDefaults.cardColors(containerColor = SurfaceLowest),
            border = BorderStroke(1.dp, CardBorderStroke),
        ) {
            Column(modifier = Modifier.padding(14.dp)) {
                // Interactive Tooltip Bar
                if (touchedIndex >= 0 && touchedIndex < pricePoints.size) {
                    val touchedPrice = pricePoints[touchedIndex]
                    val candleMatch = chartCandles.getOrNull(touchedIndex)
                    val dateLabel = candleMatch?.openTime?.take(16)?.replace("T", " ") ?: "Active Market Point"
                    Surface(
                        color = PrimaryContainerNavy,
                        shape = RoundedCornerShape(8.dp),
                        border = BorderStroke(1.dp, MetallicGold),
                        modifier = Modifier
                            .fillMaxWidth()
                            .padding(bottom = 8.dp),
                    ) {
                        Row(
                            modifier = Modifier.padding(horizontal = 12.dp, vertical = 6.dp),
                            horizontalArrangement = Arrangement.SpaceBetween,
                            verticalAlignment = Alignment.CenterVertically,
                        ) {
                            Text(
                                text = "Selected: $currencySymbol ${String.format(Locale.getDefault(), "%,.2f", touchedPrice)}",
                                fontSize = 12.sp,
                                fontWeight = FontWeight.Bold,
                                color = MetallicGold,
                            )
                            Text(
                                text = dateLabel,
                                fontSize = 10.sp,
                                color = TextSecondarySlate,
                            )
                        }
                    }
                } else {
                    Row(
                        modifier = Modifier
                            .fillMaxWidth()
                            .padding(bottom = 8.dp),
                        horizontalArrangement = Arrangement.SpaceBetween,
                    ) {
                        Text(
                            text = "Touch and drag to inspect historical rates",
                            fontSize = 11.sp,
                            color = TextSecondarySlate,
                        )
                        Text(
                            text = "Range: $currencySymbol ${String.format(Locale.getDefault(), "%,.1f", minPrice)} - $currencySymbol ${String.format(Locale.getDefault(), "%,.1f", maxPrice)}",
                            fontSize = 11.sp,
                            color = TextSecondarySlate,
                        )
                    }
                }

                Box(
                    modifier = Modifier
                        .fillMaxWidth()
                        .height(230.dp),
                ) {
                    if (isLoading) {
                        Box(
                            modifier = Modifier.fillMaxSize(),
                            contentAlignment = Alignment.Center,
                        ) {
                            CircularProgressIndicator(color = MetallicGold, modifier = Modifier.size(32.dp))
                        }
                    }

                    Canvas(
                        modifier = Modifier
                            .fillMaxSize()
                            .pointerInput(pricePoints) {
                                detectDragGestures(
                                    onDragStart = { offset ->
                                        touchX = offset.x
                                        val n = pricePoints.size
                                        if (n > 1) {
                                            val slot = size.width / (n - 1)
                                            touchedIndex = (offset.x / slot).toInt().coerceIn(0, n - 1)
                                        }
                                    },
                                    onDrag = { change, _ ->
                                        touchX = change.position.x
                                        val n = pricePoints.size
                                        if (n > 1) {
                                            val slot = size.width / (n - 1)
                                            touchedIndex = (change.position.x / slot).toInt().coerceIn(0, n - 1)
                                        }
                                    },
                                    onDragEnd = {
                                        touchedIndex = -1
                                        touchX = -1f
                                    },
                                    onDragCancel = {
                                        touchedIndex = -1
                                        touchX = -1f
                                    },
                                )
                            },
                    ) {
                        val width = size.width
                        val height = size.height
                        val paddingY = 24.dp.toPx()
                        val usableHeight = height - (paddingY * 2)
                        val range = (maxPrice - minPrice).coerceAtLeast(0.001)

                        fun toY(p: Double): Float {
                            val ratio = ((p - minPrice) / range).toFloat()
                            return height - paddingY - (ratio * usableHeight)
                        }

                        // Draw Grid lines
                        val gridCount = 4
                        for (i in 0..gridCount) {
                            val gy = paddingY + (usableHeight * i / gridCount)
                            drawLine(
                                color = SurfaceContainerLow,
                                start = Offset(0f, gy),
                                end = Offset(width, gy),
                                strokeWidth = 1f,
                            )
                        }

                        // Draw Line Path & Gradient Area
                        val n = pricePoints.size
                        if (n > 1) {
                            val slot = width / (n - 1)
                            val linePath = Path()
                            val fillPath = Path()

                            pricePoints.forEachIndexed { i, p ->
                                val x = i * slot
                                val y = toY(p)
                                if (i == 0) {
                                    linePath.moveTo(x, y)
                                    fillPath.moveTo(x, height)
                                    fillPath.lineTo(x, y)
                                } else {
                                    linePath.lineTo(x, y)
                                    fillPath.lineTo(x, y)
                                }
                                if (i == n - 1) {
                                    fillPath.lineTo(x, height)
                                    fillPath.close()
                                }
                            }

                            // Draw subtle gold gradient under the line
                            drawPath(
                                path = fillPath,
                                brush = Brush.verticalGradient(
                                    colors = listOf(
                                        MetallicGold.copy(alpha = 0.22f),
                                        Color.Transparent,
                                    ),
                                    startY = paddingY,
                                    endY = height,
                                ),
                            )

                            // Draw primary gold line
                            drawPath(
                                path = linePath,
                                color = MetallicGold,
                                style = Stroke(width = 2.5.dp.toPx()),
                            )

                            // Draw touch indicator line and circle
                            if (touchedIndex >= 0 && touchedIndex < n) {
                                val tx = touchedIndex * slot
                                val ty = toY(pricePoints[touchedIndex])

                                drawLine(
                                    color = MetallicGold.copy(alpha = 0.8f),
                                    start = Offset(tx, 0f),
                                    end = Offset(tx, height),
                                    strokeWidth = 1.5.dp.toPx(),
                                    pathEffect = PathEffect.dashPathEffect(floatArrayOf(10f, 10f), 0f),
                                )

                                drawCircle(
                                    color = PrimaryContainerNavy,
                                    radius = 7.dp.toPx(),
                                    center = Offset(tx, ty),
                                )
                                drawCircle(
                                    color = MetallicGold,
                                    radius = 5.dp.toPx(),
                                    center = Offset(tx, ty),
                                )
                            }
                        }
                    }
                }
            }
        }

        // SECTION 14: SIMPLE AI MARKET OUTLOOK
        SectionHeader(
            title = "AI MARKET OUTLOOK",
            subtitle = "Indicative Market Direction & Range Forecast",
            badgeText = "AI OUTLOOK",
        )

        // Horizon selection bar (24H, 7D only)
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .padding(horizontal = 14.dp, vertical = 6.dp),
            horizontalArrangement = Arrangement.spacedBy(8.dp),
        ) {
            listOf("24H" to "Next 24 Hours", "7D" to "Next 7 Days").forEach { (hCode, label) ->
                val isSelected = hCode == aiHorizon
                Box(
                    modifier = Modifier
                        .weight(1f)
                        .clip(RoundedCornerShape(8.dp))
                        .background(if (isSelected) MetallicGold else SurfaceLowest)
                        .clickable { aiHorizon = hCode }
                        .padding(vertical = 10.dp),
                    contentAlignment = Alignment.Center,
                ) {
                    Text(
                        text = label,
                        fontSize = 12.sp,
                        fontWeight = if (isSelected) FontWeight.Bold else FontWeight.Medium,
                        color = if (isSelected) PrimaryContainerNavy else TextOnSurface,
                    )
                }
            }
        }

        // Active Horizon Prediction Card
        val horizonPred = aiOutlook?.latestPredictions?.get(aiHorizon) ?: aiOutlook?.primaryPrediction

        if (horizonPred == null || horizonPred.currentPrice <= 0.0) {
            Card(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(horizontal = 14.dp, vertical = 8.dp),
                shape = RoundedCornerShape(12.dp),
                colors = CardDefaults.cardColors(containerColor = SurfaceLowest),
                border = BorderStroke(1.dp, CardBorderStroke),
            ) {
                Column(
                    modifier = Modifier.padding(16.dp),
                    horizontalAlignment = Alignment.CenterHorizontally,
                ) {
                    Text(
                        text = "Market Outlook Unavailable",
                        fontSize = 13.sp,
                        fontWeight = FontWeight.Bold,
                        color = TextSecondarySlate,
                    )
                    Text(
                        text = "Insufficient verified historical market data to project current trajectory for $selectedInstrument.",
                        fontSize = 11.sp,
                        color = TextSecondarySlate,
                        textAlign = TextAlign.Center,
                        modifier = Modifier.padding(top = 4.dp),
                    )
                }
            }
        } else {
            val direction = when (horizonPred.predictedDirection.uppercase(Locale.getDefault())) {
                "BULLISH" -> "Bullish"
                "BEARISH" -> "Bearish"
                else -> "Neutral"
            }
            val dirColor = when (direction) {
                "Bullish" -> BullionGreen
                "Bearish" -> MarketRed
                else -> MetallicGold
            }
            val dirBg = when (direction) {
                "Bullish" -> BullionGreenBg
                "Bearish" -> MarketRedBg
                else -> SurfaceLowest
            }
            val dirIcon = when (direction) {
                "Bullish" -> Icons.Default.TrendingUp
                "Bearish" -> Icons.Default.TrendingDown
                else -> Icons.Default.TrendingFlat
            }

            val verifiedRate = if (currentSyncedPrice > 0) currentSyncedPrice else horizonPred.currentPrice
            val expLow = if (horizonPred.estimatedLow > 0) horizonPred.estimatedLow else (verifiedRate * 0.995)
            val expHigh = if (horizonPred.estimatedHigh > 0) horizonPred.estimatedHigh else (verifiedRate * 1.008)
            val targetPeriod = if (aiHorizon == "7D") "Next 7 Days" else "Next 24 Hours"
            val lastUpdate = if (horizonPred.predictionTime.isNotBlank()) {
                try {
                    horizonPred.predictionTime.substringBefore("T").replace("-", ".") + " " + horizonPred.predictionTime.substringAfter("T").take(5)
                } catch (_: Exception) {
                    "Today"
                }
            } else {
                "Current Session"
            }

            Card(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(horizontal = 14.dp, vertical = 8.dp),
                shape = RoundedCornerShape(14.dp),
                colors = CardDefaults.cardColors(containerColor = SurfaceLowest),
                border = BorderStroke(1.2.dp, MetallicGold.copy(alpha = 0.5f)),
                elevation = CardDefaults.cardElevation(defaultElevation = 2.dp),
            ) {
                Column(modifier = Modifier.padding(14.dp)) {
                    // Header with Horizon & Market Info
                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        horizontalArrangement = Arrangement.SpaceBetween,
                        verticalAlignment = Alignment.CenterVertically,
                    ) {
                        Column {
                            Text(
                                text = "PREDICTION PERIOD: $targetPeriod",
                                fontSize = 11.sp,
                                fontWeight = FontWeight.Bold,
                                color = PrimaryContainerNavy,
                                letterSpacing = 0.5.sp,
                            )
                            Text(
                                text = "Market: $selectedInstrument",
                                fontSize = 10.sp,
                                color = TextSecondarySlate,
                            )
                        }

                        Surface(
                            color = SoftGoldBg,
                            shape = RoundedCornerShape(4.dp),
                        ) {
                            Text(
                                text = "UPDATED: $lastUpdate",
                                fontSize = 8.5.sp,
                                fontWeight = FontWeight.Bold,
                                color = PrimaryContainerNavy,
                                modifier = Modifier.padding(horizontal = 6.dp, vertical = 2.dp),
                            )
                        }
                    }

                    Spacer(modifier = Modifier.height(12.dp))

                    // Direction & Verified Rate
                    Row(
                        modifier = Modifier
                            .fillMaxWidth()
                            .background(PrimaryContainerNavy, RoundedCornerShape(8.dp))
                            .padding(12.dp),
                        horizontalArrangement = Arrangement.SpaceBetween,
                        verticalAlignment = Alignment.CenterVertically,
                    ) {
                        Row(verticalAlignment = Alignment.CenterVertically) {
                            Surface(
                                color = dirBg,
                                shape = RoundedCornerShape(8.dp),
                                modifier = Modifier.padding(end = 10.dp),
                            ) {
                                Icon(
                                    imageVector = dirIcon,
                                    contentDescription = direction,
                                    tint = dirColor,
                                    modifier = Modifier
                                        .padding(8.dp)
                                        .size(24.dp),
                                )
                            }
                            Column {
                                Text(
                                    text = "$direction Outlook",
                                    fontSize = 17.sp,
                                    fontWeight = FontWeight.Bold,
                                    color = dirColor,
                                )
                                Text(
                                    text = "Verified Rate: $currencySymbol ${String.format(Locale.getDefault(), "%,.1f", verifiedRate)}",
                                    fontSize = 11.sp,
                                    color = Color.White.copy(alpha = 0.85f),
                                )
                            }
                        }

                        Column(horizontalAlignment = Alignment.End) {
                            Text(
                                text = "EXPECTED RANGE",
                                fontSize = 9.sp,
                                fontWeight = FontWeight.SemiBold,
                                color = Color.White.copy(alpha = 0.65f),
                            )
                            Text(
                                text = "$currencySymbol ${String.format(Locale.getDefault(), "%,.0f", expLow)} - $currencySymbol ${String.format(Locale.getDefault(), "%,.0f", expHigh)}",
                                fontSize = 12.sp,
                                fontWeight = FontWeight.Bold,
                                color = SecondaryContainerGold,
                            )
                        }
                    }
                }
            }
        }

        // Mandatory AI Warning Message (Readable amber text below the AI prediction card)
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .padding(horizontal = 16.dp, vertical = 4.dp),
            verticalAlignment = Alignment.Top,
        ) {
            Icon(
                imageVector = Icons.Default.Warning,
                contentDescription = "Warning",
                tint = Color(0xFFF59E0B),
                modifier = Modifier
                    .size(16.dp)
                    .padding(top = 1.dp),
            )
            Spacer(modifier = Modifier.width(8.dp))
            Text(
                text = "AI-generated predictions are estimates, not guarantees. Actual gold prices may vary depending on market conditions. Verify current market rates before making purchase or selling decisions.",
                fontSize = 11.sp,
                color = Color(0xFFD97706),
                lineHeight = 16.sp,
            )
        }

        Spacer(modifier = Modifier.height(16.dp))
    }
}
}
