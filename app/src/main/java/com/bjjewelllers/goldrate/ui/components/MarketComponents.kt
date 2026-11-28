package com.bjjewelllers.goldrate.ui.components

import java.util.Locale
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.ArrowDropDown
import androidx.compose.material.icons.filled.ArrowDropUp
import androidx.compose.material.icons.filled.MonetizationOn
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.Icon
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.bjjewelllers.goldrate.data.model.GoldRateItem
import com.bjjewelllers.goldrate.ui.theme.BullionGreen
import com.bjjewelllers.goldrate.ui.theme.BullionGreenBg
import com.bjjewelllers.goldrate.ui.theme.CardBorderStroke
import androidx.compose.animation.animateColorAsState
import androidx.compose.animation.core.tween
import androidx.compose.runtime.remember
import androidx.compose.runtime.getValue
import com.bjjewelllers.goldrate.data.model.PriceDeltaDirection
import com.bjjewelllers.goldrate.ui.theme.MarketRed
import com.bjjewelllers.goldrate.ui.theme.MarketRedBg
import com.bjjewelllers.goldrate.ui.theme.MetallicGold
import com.bjjewelllers.goldrate.ui.theme.SecondaryFixedGold
import com.bjjewelllers.goldrate.ui.theme.SoftGoldBg
import com.bjjewelllers.goldrate.ui.theme.SurfaceLowest
import com.bjjewelllers.goldrate.ui.theme.TextOnSurface
import com.bjjewelllers.goldrate.ui.theme.TextOnSurfaceVariant
import com.bjjewelllers.goldrate.ui.theme.TextSecondarySlate

@Composable
fun GoldRateCard(
    item: GoldRateItem,
    modifier: Modifier = Modifier,
    onClick: () -> Unit = {},
) {
    val isFlashing = remember(item.lastPriceChangeEpoch) {
        item.lastPriceChangeEpoch > 0 && (System.currentTimeMillis() - item.lastPriceChangeEpoch) < 600
    }
    val targetBgColor = when {
        isFlashing && item.deltaDirection == PriceDeltaDirection.UP -> BullionGreen.copy(alpha = 0.30f)
        isFlashing && item.deltaDirection == PriceDeltaDirection.DOWN -> MarketRed.copy(alpha = 0.30f)
        else -> SurfaceLowest
    }
    val animatedBgColor by animateColorAsState(
        targetValue = targetBgColor,
        animationSpec = tween(durationMillis = if (isFlashing) 150 else 450),
        label = "priceFlashColor"
    )

    Card(
        modifier = modifier.clickable { onClick() },
        shape = RoundedCornerShape(12.dp),
        colors = CardDefaults.cardColors(containerColor = animatedBgColor),
        border = BorderStroke(1.dp, CardBorderStroke),
        elevation = CardDefaults.cardElevation(defaultElevation = 2.dp),
    ) {
        Column(
            modifier = Modifier.padding(12.dp),
        ) {
            Row(
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.SpaceBetween,
                modifier = Modifier.fillMaxWidth(),
            ) {
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Box(
                        modifier = Modifier
                            .size(24.dp)
                            .clip(RoundedCornerShape(4.dp))
                            .background(SecondaryFixedGold),
                        contentAlignment = Alignment.Center,
                    ) {
                        Icon(
                            imageVector = Icons.Default.MonetizationOn,
                            contentDescription = null,
                            tint = SecondaryFixedGold,
                            modifier = Modifier.size(16.dp),
                        )
                    }
                    Spacer(modifier = Modifier.width(6.dp))
                    Text(
                        text = "${item.title} (${item.unit})",
                        fontSize = 11.5.sp,
                        fontWeight = FontWeight.SemiBold,
                        color = TextOnSurfaceVariant,
                        maxLines = 1,
                        overflow = androidx.compose.ui.text.style.TextOverflow.Ellipsis,
                    )
                }
            }

            Spacer(modifier = Modifier.height(8.dp))

            Text(
                text = if (item.priceInr > 0) "₹ ${String.format(Locale.getDefault(), "%,.0f", item.priceInr)}" else "Rate unavailable",
                fontSize = 17.sp,
                fontWeight = FontWeight.Bold,
                color = TextOnSurface,
                maxLines = 1,
                overflow = androidx.compose.ui.text.style.TextOverflow.Ellipsis,
            )

            Spacer(modifier = Modifier.height(6.dp))

            DeltaChip(
                isUp = item.isUp,
                changePercent = item.changePercent,
                changeAmount = item.changeAmount,
            )
        }
    }
}

@Composable
fun DeltaChip(
    isUp: Boolean,
    changePercent: Double,
    changeAmount: Double,
    modifier: Modifier = Modifier,
) {
    val bgColor = if (isUp) BullionGreenBg else MarketRedBg
    val contentColor = if (isUp) BullionGreen else MarketRed
    val arrowIcon = if (isUp) Icons.Default.ArrowDropUp else Icons.Default.ArrowDropDown
    val sign = if (isUp) "+" else "-"

    Surface(
        color = bgColor,
        shape = RoundedCornerShape(12.dp),
        modifier = modifier,
    ) {
        Row(
            verticalAlignment = Alignment.CenterVertically,
            modifier = Modifier.padding(horizontal = 8.dp, vertical = 2.dp),
        ) {
            Icon(
                imageVector = arrowIcon,
                contentDescription = null,
                tint = contentColor,
                modifier = Modifier.size(14.dp),
            )
            Text(
                text = "$sign${String.format(Locale.getDefault(), "%.2f", kotlin.math.abs(changePercent))}%",
                fontSize = 10.sp,
                fontWeight = FontWeight.Bold,
                color = contentColor,
            )
            Spacer(modifier = Modifier.width(4.dp))
            Text(
                text = "($sign${kotlin.math.abs(changeAmount).toInt()})",
                fontSize = 10.sp,
                color = TextSecondarySlate,
            )
        }
    }
}

@Composable
fun SectionHeader(
    title: String,
    subtitle: String? = null,
    badgeText: String? = null,
    onSeeAllClick: (() -> Unit)? = null,
) {
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .padding(vertical = 6.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.SpaceBetween,
    ) {
        Column(modifier = Modifier.weight(1f, fill = false)) {
            Row(verticalAlignment = Alignment.CenterVertically) {
                Text(
                    text = title,
                    fontSize = 15.sp,
                    fontWeight = FontWeight.Bold,
                    color = TextOnSurface,
                    maxLines = 1,
                    overflow = androidx.compose.ui.text.style.TextOverflow.Ellipsis,
                )
                if (badgeText != null) {
                    Spacer(modifier = Modifier.width(6.dp))
                    Box(
                        modifier = Modifier
                            .clip(RoundedCornerShape(4.dp))
                            .background(SoftGoldBg)
                            .padding(horizontal = 6.dp, vertical = 2.dp),
                    ) {
                        Text(
                            text = badgeText,
                            fontSize = 9.sp,
                            fontWeight = FontWeight.Bold,
                            color = MetallicGold,
                            maxLines = 1,
                        )
                    }
                }
            }
            subtitle?.let {
                Text(
                    text = it,
                    fontSize = 11.sp,
                    color = TextSecondarySlate,
                    maxLines = 1,
                    overflow = androidx.compose.ui.text.style.TextOverflow.Ellipsis,
                )
            }
        }
        if (onSeeAllClick != null) {
            Text(
                text = "See All",
                fontSize = 12.sp,
                fontWeight = FontWeight.Bold,
                color = MetallicGold,
                modifier = Modifier
                    .clickable { onSeeAllClick() }
                    .padding(start = 8.dp),
            )
        }
    }
}

@Composable
fun FilterPill(
    label: String,
    isSelected: Boolean,
    onClick: () -> Unit,
) {
    Box(
        modifier = Modifier
            .clip(RoundedCornerShape(16.dp))
            .background(if (isSelected) MetallicGold else SurfaceLowest)
            .border(
                width = 1.dp,
                color = if (isSelected) MetallicGold else CardBorderStroke,
                shape = RoundedCornerShape(16.dp),
            )
            .clickable { onClick() }
            .padding(horizontal = 14.dp, vertical = 7.dp),
        contentAlignment = Alignment.Center,
    ) {
        Text(
            text = label,
            fontSize = 12.sp,
            fontWeight = if (isSelected) FontWeight.Bold else FontWeight.Medium,
            color = if (isSelected) Color.White else TextOnSurfaceVariant,
            maxLines = 1,
        )
    }
}
