package com.bjjewelllers.goldrate.ui.screens.history

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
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
import androidx.compose.material.icons.filled.History
import androidx.compose.material.icons.filled.Refresh
import androidx.compose.material.icons.filled.Verified
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.bjjewelllers.goldrate.data.repository.BullionRepository
import com.bjjewelllers.goldrate.ui.components.DeltaChip
import com.bjjewelllers.goldrate.ui.theme.BullionGreen
import com.bjjewelllers.goldrate.ui.theme.BullionGreenBg
import com.bjjewelllers.goldrate.ui.theme.CardBorderStroke
import com.bjjewelllers.goldrate.ui.theme.MetallicGold
import com.bjjewelllers.goldrate.ui.theme.PrimaryContainerNavy
import com.bjjewelllers.goldrate.ui.theme.ScaffoldBg
import com.bjjewelllers.goldrate.ui.theme.SoftGoldBg
import com.bjjewelllers.goldrate.ui.theme.SurfaceContainerLow
import com.bjjewelllers.goldrate.ui.theme.SurfaceLowest
import com.bjjewelllers.goldrate.ui.theme.TextOnSurface
import com.bjjewelllers.goldrate.ui.theme.TextSecondarySlate
import kotlinx.coroutines.launch
import java.util.Locale

@Composable
fun PurchaseHistoryScreen() {
    val scope = rememberCoroutineScope()
    var selectedCategory by remember { mutableStateOf("All Categories") }
    var selectedMetal by remember { mutableStateOf("All Metals") }

    val rateHistory by BullionRepository.rateHistoryFlow.collectAsState()

    LaunchedEffect(Unit) {
        BullionRepository.refreshRateHistory()
    }

    val categories = listOf("All Categories", "Coimbatore CJA", "Physical Bullion", "Indian Spot", "Global Spot", "MCX Futures")
    val metals = listOf("All Metals", "Gold 24K", "Gold 22K", "Gold 18K", "Silver")

    val filteredRecords = remember(rateHistory, selectedCategory, selectedMetal) {
        rateHistory.filter { item ->
            val matchCat = when (selectedCategory) {
                "Coimbatore CJA" -> item.marketType.contains("COIMBATORE") || item.marketType.contains("CJA")
                "Physical Bullion" -> item.marketType.contains("DEALER") || item.marketType.contains("PHYSICAL") || item.provider.contains("SLN")
                "Indian Spot" -> item.marketType.contains("IBJA") || item.currency == "INR"
                "Global Spot" -> item.marketType.contains("GLOBAL") || item.currency == "USD"
                "MCX Futures" -> item.marketType.contains("MCX") || item.instrument.contains("MCX")
                else -> true
            }
            val matchMetal = when (selectedMetal) {
                "Gold 24K" -> item.instrument.contains("24K") || item.instrument.contains("XAU")
                "Gold 22K" -> item.instrument.contains("22K")
                "Gold 18K" -> item.instrument.contains("18K")
                "Silver" -> item.instrument.contains("SILVER") || item.instrument.contains("XAG")
                else -> true
            }
            matchCat && matchMetal
        }
    }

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
                .padding(horizontal = 14.dp, vertical = 10.dp),
            verticalArrangement = Arrangement.spacedBy(10.dp),
        ) {
            // Header Summary Card
        Card(
            modifier = Modifier.fillMaxWidth(),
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
                            text = "MARKET RATE AUDIT & ARCHIVES",
                            fontSize = 11.sp,
                            fontWeight = FontWeight.Bold,
                            color = MetallicGold,
                            letterSpacing = 1.sp,
                        )
                        Text(
                            text = "Rate History",
                            fontSize = 20.sp,
                            fontWeight = FontWeight.Bold,
                            color = TextOnSurface,
                        )
                        Text(
                            text = "Verified PostgreSQL quotes • CJA, IBJA, SLN & GoldAPI.io",
                            fontSize = 11.sp,
                            color = TextSecondarySlate,
                        )
                    }

                    IconButton(
                        onClick = {
                            scope.launch { BullionRepository.refreshRateHistory() }
                        },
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
                ) {
                    Column {
                        Text(text = "TOTAL ARCHIVES", fontSize = 10.sp, color = TextSecondarySlate)
                        Text(
                            text = "${rateHistory.size} Records",
                            fontSize = 13.sp,
                            fontWeight = FontWeight.Bold,
                            color = TextOnSurface,
                        )
                    }
                    Column {
                        Text(text = "FILTER MATCHES", fontSize = 10.sp, color = TextSecondarySlate)
                        Text(
                            text = "${filteredRecords.size} Quotes",
                            fontSize = 13.sp,
                            fontWeight = FontWeight.Bold,
                            color = MetallicGold,
                        )
                    }
                    Column {
                        Text(text = "AUDIT STATUS", fontSize = 10.sp, color = TextSecondarySlate)
                        Text(
                            text = "VERIFIED",
                            fontSize = 13.sp,
                            fontWeight = FontWeight.Bold,
                            color = BullionGreen,
                        )
                    }
                }
            }
        }

        // Category Filter Chips
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .horizontalScroll(rememberScrollState()),
            horizontalArrangement = Arrangement.spacedBy(8.dp),
        ) {
            categories.forEach { cat ->
                val isSelected = cat == selectedCategory
                Box(
                    modifier = Modifier
                        .clip(RoundedCornerShape(18.dp))
                        .background(if (isSelected) MetallicGold else SurfaceLowest)
                        .clickable { selectedCategory = cat }
                        .padding(horizontal = 14.dp, vertical = 6.dp),
                ) {
                    Text(
                        text = cat,
                        fontSize = 11.sp,
                        fontWeight = if (isSelected) FontWeight.Bold else FontWeight.Medium,
                        color = if (isSelected) PrimaryContainerNavy else TextOnSurface,
                    )
                }
            }
        }

        // Metal Filter Chips
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .horizontalScroll(rememberScrollState()),
            horizontalArrangement = Arrangement.spacedBy(8.dp),
        ) {
            metals.forEach { m ->
                val isSelected = m == selectedMetal
                Box(
                    modifier = Modifier
                        .clip(RoundedCornerShape(18.dp))
                        .background(if (isSelected) SoftGoldBg else SurfaceLowest)
                        .clickable { selectedMetal = m }
                        .padding(horizontal = 12.dp, vertical = 5.dp),
                ) {
                    Text(
                        text = m,
                        fontSize = 11.sp,
                        fontWeight = if (isSelected) FontWeight.Bold else FontWeight.Normal,
                        color = if (isSelected) MetallicGold else TextSecondarySlate,
                    )
                }
            }
        }

        Spacer(modifier = Modifier.height(4.dp))

        // History Records List
        if (filteredRecords.isEmpty()) {
            Card(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(vertical = 20.dp),
                shape = RoundedCornerShape(12.dp),
                colors = CardDefaults.cardColors(containerColor = SurfaceLowest),
                border = BorderStroke(1.dp, CardBorderStroke),
            ) {
                Column(
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(24.dp),
                    horizontalAlignment = Alignment.CenterHorizontally,
                ) {
                    Icon(
                        imageVector = Icons.Default.History,
                        contentDescription = null,
                        tint = TextSecondarySlate,
                        modifier = Modifier.size(36.dp),
                    )
                    Spacer(modifier = Modifier.height(8.dp))
                    Text(
                        text = "No rate records found for selected filters.",
                        fontSize = 13.sp,
                        color = TextSecondarySlate,
                    )
                    Text(
                        text = "Historical records are collected automatically during every market cycle.",
                        fontSize = 11.sp,
                        color = TextSecondarySlate.copy(alpha = 0.7f),
                    )
                }
            }
        } else {
            filteredRecords.forEach { item ->
                Card(
                    modifier = Modifier.fillMaxWidth(),
                    shape = RoundedCornerShape(12.dp),
                    colors = CardDefaults.cardColors(containerColor = SurfaceLowest),
                    border = BorderStroke(1.dp, CardBorderStroke),
                ) {
                    Column(modifier = Modifier.padding(14.dp)) {
                        Row(
                            modifier = Modifier.fillMaxWidth(),
                            horizontalArrangement = Arrangement.SpaceBetween,
                            verticalAlignment = Alignment.CenterVertically,
                        ) {
                            Column {
                                Text(
                                    text = item.instrument.replace("_", " "),
                                    fontSize = 14.sp,
                                    fontWeight = FontWeight.Bold,
                                    color = TextOnSurface,
                                )
                                Text(
                                    text = "${item.marketType.replace("_", " ")} • ${item.unit}",
                                    fontSize = 11.sp,
                                    color = TextSecondarySlate,
                                )
                            }

                            Column(horizontalAlignment = Alignment.End) {
                                val curr = if (item.currency == "USD") "$" else "₹"
                                Text(
                                    text = "$curr ${String.format(Locale.getDefault(), "%,.2f", item.price)}",
                                    fontSize = 15.sp,
                                    fontWeight = FontWeight.Bold,
                                    color = MetallicGold,
                                )
                                DeltaChip(
                                    isUp = item.changeAmount >= 0,
                                    changePercent = item.changePercent,
                                    changeAmount = item.changeAmount,
                                )
                            }
                        }

                        Spacer(modifier = Modifier.height(10.dp))
                        HorizontalDivider(color = SurfaceContainerLow)
                        Spacer(modifier = Modifier.height(8.dp))

                        Row(
                            modifier = Modifier.fillMaxWidth(),
                            horizontalArrangement = Arrangement.SpaceBetween,
                            verticalAlignment = Alignment.CenterVertically,
                        ) {
                            Row(verticalAlignment = Alignment.CenterVertically) {
                                Icon(
                                    imageVector = Icons.Default.Verified,
                                    contentDescription = null,
                                    tint = BullionGreen,
                                    modifier = Modifier.size(14.dp),
                                )
                                Spacer(modifier = Modifier.width(4.dp))
                                Text(
                                    text = item.provider,
                                    fontSize = 11.sp,
                                    fontWeight = FontWeight.SemiBold,
                                    color = BullionGreen,
                                )
                            }

                            Text(
                                text = item.sourceTimestamp.take(19).replace("T", " "),
                                fontSize = 10.sp,
                                color = TextSecondarySlate,
                            )
                        }
                    }
                }
            }
        }

        Spacer(modifier = Modifier.height(32.dp))
    }
}
}
