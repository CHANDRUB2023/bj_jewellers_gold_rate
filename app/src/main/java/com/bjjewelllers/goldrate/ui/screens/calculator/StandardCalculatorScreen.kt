package com.bjjewelllers.goldrate.ui.screens.calculator

import android.content.ClipData
import android.content.ClipboardManager
import android.content.Context
import android.widget.Toast
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.aspectRatio
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.layout.wrapContentWidth
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Backspace
import androidx.compose.material.icons.filled.ContentCopy
import androidx.compose.material.icons.filled.DeleteSweep
import androidx.compose.material.icons.filled.History
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateListOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.bjjewelllers.goldrate.ui.theme.CardBorderStroke
import com.bjjewelllers.goldrate.ui.theme.MetallicGold
import com.bjjewelllers.goldrate.ui.theme.PrimaryContainerNavy
import com.bjjewelllers.goldrate.ui.theme.ScaffoldBg
import com.bjjewelllers.goldrate.ui.theme.SecondaryContainerGold
import com.bjjewelllers.goldrate.ui.theme.SoftGoldBg
import com.bjjewelllers.goldrate.ui.theme.SurfaceContainerLow
import com.bjjewelllers.goldrate.ui.theme.SurfaceLowest
import com.bjjewelllers.goldrate.ui.theme.TextOnSurface
import com.bjjewelllers.goldrate.ui.theme.TextSecondarySlate
import java.math.BigDecimal
import java.math.RoundingMode
import java.text.NumberFormat
import java.util.Locale

data class CalculationRecord(
    val expression: String,
    val result: String,
    val timestamp: String = "",
)

@Composable
fun StandardCalculatorScreen() {
    val context = LocalContext.current
    var displayValue by remember { mutableStateOf("0") }
    var expressionString by remember { mutableStateOf("") }
    var storedOperand by remember { mutableStateOf<BigDecimal?>(null) }
    var pendingOperator by remember { mutableStateOf<String?>(null) }
    var isNewOperand by remember { mutableStateOf(false) }
    var showHistoryDialog by remember { mutableStateOf(false) }
    val historyList = remember { mutableStateListOf<CalculationRecord>() }

    fun copyToClipboard(text: String) {
        val clipboard = context.getSystemService(Context.CLIPBOARD_SERVICE) as ClipboardManager
        val clip = ClipData.newPlainText("Calculator Result", text)
        clipboard.setPrimaryClip(clip)
        Toast.makeText(context, "Copied: $text", Toast.LENGTH_SHORT).show()
    }

    fun formatIndianNumber(numStr: String): String {
        return try {
            if (numStr == "Error" || numStr.isEmpty()) return numStr
            val parts = numStr.split(".")
            val integerPart = parts[0]
            val decimalPart = if (parts.size > 1) ".${parts[1]}" else ""

            val bd = BigDecimal(integerPart)
            val nf = NumberFormat.getCurrencyInstance(Locale("en", "IN"))
            val formattedCurrency = nf.format(bd)
            // Strip out currency symbol and trim
            val cleaned = formattedCurrency.replace("₹", "").replace("Rs.", "").trim()
            cleaned + decimalPart
        } catch (e: Exception) {
            numStr
        }
    }

    fun onDigit(d: String) {
        if (displayValue == "Error" || isNewOperand || displayValue == "0") {
            displayValue = d
            isNewOperand = false
        } else {
            if (displayValue.length < 15) {
                displayValue += d
            }
        }
    }

    fun onDoubleZero() {
        if (displayValue == "Error" || isNewOperand || displayValue == "0") {
            displayValue = "0"
            isNewOperand = false
        } else {
            if (displayValue.length < 14) {
                displayValue += "00"
            }
        }
    }

    fun onDecimal() {
        if (displayValue == "Error" || isNewOperand) {
            displayValue = "0."
            isNewOperand = false
        } else if (!displayValue.contains(".")) {
            displayValue += "."
        }
    }

    fun onBackspace() {
        if (displayValue != "Error" && displayValue.isNotEmpty()) {
            displayValue = if (displayValue.length > 1) {
                displayValue.dropLast(1)
            } else {
                "0"
            }
        }
    }

    fun onClear() {
        displayValue = "0"
        expressionString = ""
        storedOperand = null
        pendingOperator = null
        isNewOperand = false
    }

    fun calculate(op1: BigDecimal, op2: BigDecimal, operator: String): BigDecimal? {
        return try {
            when (operator) {
                "+" -> op1.add(op2)
                "-" -> op1.subtract(op2)
                "×" -> op1.multiply(op2)
                "÷" -> {
                    if (op2.compareTo(BigDecimal.ZERO) == 0) null
                    else op1.divide(op2, 10, RoundingMode.HALF_UP).stripTrailingZeros()
                }
                else -> op2
            }
        } catch (e: Exception) {
            null
        }
    }

    fun onOperator(op: String) {
        try {
            val current = BigDecimal(displayValue)
            if (storedOperand == null) {
                storedOperand = current
                pendingOperator = op
                expressionString = "${stripZeroes(current)} $op"
                isNewOperand = true
            } else if (pendingOperator != null && !isNewOperand) {
                val res = calculate(storedOperand!!, current, pendingOperator!!)
                if (res == null) {
                    displayValue = "Error"
                    storedOperand = null
                    pendingOperator = null
                    expressionString = ""
                } else {
                    storedOperand = res
                    pendingOperator = op
                    displayValue = stripZeroes(res)
                    expressionString = "${stripZeroes(res)} $op"
                    isNewOperand = true
                }
            } else {
                pendingOperator = op
                expressionString = "${stripZeroes(storedOperand!!)} $op"
            }
        } catch (e: Exception) {
            displayValue = "Error"
        }
    }

    fun onPercentage() {
        try {
            val current = BigDecimal(displayValue)
            val result = if (storedOperand != null && (pendingOperator == "+" || pendingOperator == "-")) {
                // Percentage of the base number: e.g. 100 + 10% = 100 + 10
                storedOperand!!.multiply(current).divide(BigDecimal("100"), 6, RoundingMode.HALF_UP)
            } else {
                current.divide(BigDecimal("100"), 6, RoundingMode.HALF_UP)
            }
            displayValue = stripZeroes(result)
        } catch (e: Exception) {
            displayValue = "Error"
        }
    }

    fun onEquals() {
        if (storedOperand != null && pendingOperator != null) {
            try {
                val current = BigDecimal(displayValue)
                val res = calculate(storedOperand!!, current, pendingOperator!!)
                val expr = "${stripZeroes(storedOperand!!)} $pendingOperator ${stripZeroes(current)}"

                if (res == null) {
                    displayValue = "Cannot divide by 0"
                    historyList.add(0, CalculationRecord(expr, "Error"))
                } else {
                    val formattedRes = stripZeroes(res)
                    historyList.add(0, CalculationRecord(expr, formattedRes))
                    displayValue = formattedRes
                    expressionString = "$expr ="
                }
                storedOperand = null
                pendingOperator = null
                isNewOperand = true
            } catch (e: Exception) {
                displayValue = "Error"
            }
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
                .widthIn(max = 480.dp)
                .verticalScroll(rememberScrollState())
                .padding(16.dp),
            verticalArrangement = Arrangement.spacedBy(14.dp),
        ) {
            // Display Area
            Card(
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(16.dp),
                colors = CardDefaults.cardColors(containerColor = PrimaryContainerNavy),
                elevation = CardDefaults.cardElevation(defaultElevation = 4.dp),
            ) {
                Column(
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(20.dp),
                    horizontalAlignment = Alignment.End,
                ) {
                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        horizontalArrangement = Arrangement.SpaceBetween,
                        verticalAlignment = Alignment.CenterVertically,
                    ) {
                        Text(
                            text = "STANDARD CALCULATOR",
                            color = SecondaryContainerGold,
                            fontSize = 12.sp,
                            fontWeight = FontWeight.Bold,
                            letterSpacing = 1.sp,
                        )
                        Row {
                            IconButton(onClick = { showHistoryDialog = !showHistoryDialog }) {
                                Icon(
                                    imageVector = Icons.Default.History,
                                    contentDescription = "History",
                                    tint = if (showHistoryDialog) MetallicGold else Color.White.copy(alpha = 0.7f),
                                )
                            }
                            IconButton(onClick = { copyToClipboard(displayValue) }) {
                                Icon(
                                    imageVector = Icons.Default.ContentCopy,
                                    contentDescription = "Copy Result",
                                    tint = Color.White.copy(alpha = 0.7f),
                                )
                            }
                        }
                    }

                    Spacer(modifier = Modifier.height(8.dp))

                    Text(
                        text = expressionString.ifEmpty { " " },
                        color = Color.White.copy(alpha = 0.6f),
                        fontSize = 15.sp,
                        fontFamily = FontFamily.Monospace,
                        textAlign = TextAlign.End,
                        modifier = Modifier.fillMaxWidth(),
                        maxLines = 1,
                    )

                    Spacer(modifier = Modifier.height(4.dp))

                    Text(
                        text = displayValue,
                        color = Color.White,
                        fontSize = when {
                            displayValue.length > 14 -> 22.sp
                            displayValue.length > 10 -> 28.sp
                            else -> 38.sp
                        },
                        fontWeight = FontWeight.Bold,
                        fontFamily = FontFamily.Monospace,
                        textAlign = TextAlign.End,
                        modifier = Modifier
                            .fillMaxWidth()
                            .horizontalScroll(rememberScrollState()),
                        maxLines = 1,
                    )
                }
            }

            if (showHistoryDialog) {
                // History Slide-in Card
                Card(
                    modifier = Modifier
                        .fillMaxWidth()
                        .height(220.dp)
                        .padding(vertical = 4.dp),
                    shape = RoundedCornerShape(12.dp),
                    colors = CardDefaults.cardColors(containerColor = SurfaceLowest),
                ) {
                    Column(modifier = Modifier.padding(12.dp)) {
                        Row(
                            modifier = Modifier.fillMaxWidth(),
                            horizontalArrangement = Arrangement.SpaceBetween,
                            verticalAlignment = Alignment.CenterVertically,
                        ) {
                            Text(
                                text = "Calculation History",
                                fontWeight = FontWeight.Bold,
                                color = TextOnSurface,
                                fontSize = 14.sp,
                            )
                            IconButton(onClick = { historyList.clear() }) {
                                Icon(
                                    imageVector = Icons.Default.DeleteSweep,
                                    contentDescription = "Clear History",
                                    tint = TextSecondarySlate,
                                )
                            }
                        }
                        HorizontalDivider(color = CardBorderStroke)
                        if (historyList.isEmpty()) {
                            Box(
                                modifier = Modifier
                                    .fillMaxWidth()
                                    .weight(1f),
                                contentAlignment = Alignment.Center,
                            ) {
                                Text("No history yet", color = TextSecondarySlate, fontSize = 12.sp)
                            }
                        } else {
                            LazyColumn(modifier = Modifier.weight(1f)) {
                                items(historyList) { item ->
                                    Row(
                                        modifier = Modifier
                                            .fillMaxWidth()
                                            .clickable {
                                                displayValue = item.result
                                                isNewOperand = true
                                                showHistoryDialog = false
                                            }
                                            .padding(vertical = 8.dp),
                                        horizontalArrangement = Arrangement.SpaceBetween,
                                        verticalAlignment = Alignment.CenterVertically,
                                    ) {
                                        Text(
                                            text = "${item.expression} =",
                                            color = TextSecondarySlate,
                                            fontSize = 13.sp,
                                        )
                                        Text(
                                            text = item.result,
                                            fontWeight = FontWeight.Bold,
                                            color = MetallicGold,
                                            fontSize = 15.sp,
                                        )
                                    }
                                    HorizontalDivider(color = CardBorderStroke.copy(alpha = 0.5f))
                                }
                            }
                        }
                    }
                }
            }

            // Keypad Grid
            Column(
                modifier = Modifier.fillMaxWidth(),
                verticalArrangement = Arrangement.spacedBy(10.dp),
            ) {
                // Row 1: AC, Backspace, %, ÷
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.spacedBy(10.dp),
                ) {
                    CalcButton("AC", Modifier.weight(1f), isSpecial = true) { onClear() }
                    CalcIconButton(Icons.Default.Backspace, Modifier.weight(1f), isSpecial = true) { onBackspace() }
                    CalcButton("%", Modifier.weight(1f), isSpecial = true) { onPercentage() }
                    CalcButton("÷", Modifier.weight(1f), isOperator = true) { onOperator("÷") }
                }

                // Row 2: 7, 8, 9, ×
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.spacedBy(10.dp),
                ) {
                    CalcButton("7", Modifier.weight(1f)) { onDigit("7") }
                    CalcButton("8", Modifier.weight(1f)) { onDigit("8") }
                    CalcButton("9", Modifier.weight(1f)) { onDigit("9") }
                    CalcButton("×", Modifier.weight(1f), isOperator = true) { onOperator("×") }
                }

                // Row 3: 4, 5, 6, -
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.spacedBy(10.dp),
                ) {
                    CalcButton("4", Modifier.weight(1f)) { onDigit("4") }
                    CalcButton("5", Modifier.weight(1f)) { onDigit("5") }
                    CalcButton("6", Modifier.weight(1f)) { onDigit("6") }
                    CalcButton("-", Modifier.weight(1f), isOperator = true) { onOperator("-") }
                }

                // Row 4: 1, 2, 3, +
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.spacedBy(10.dp),
                ) {
                    CalcButton("1", Modifier.weight(1f)) { onDigit("1") }
                    CalcButton("2", Modifier.weight(1f)) { onDigit("2") }
                    CalcButton("3", Modifier.weight(1f)) { onDigit("3") }
                    CalcButton("+", Modifier.weight(1f), isOperator = true) { onOperator("+") }
                }

                // Row 5: 00, 0, ., =
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.spacedBy(10.dp),
                ) {
                    CalcButton("00", Modifier.weight(1f)) { onDoubleZero() }
                    CalcButton("0", Modifier.weight(1f)) { onDigit("0") }
                    CalcButton(".", Modifier.weight(1f)) { onDecimal() }
                    CalcButton("=", Modifier.weight(1f), isPrimaryAction = true) { onEquals() }
                }
            }

            Spacer(modifier = Modifier.height(24.dp))
        }
    }
}

private fun stripZeroes(bd: BigDecimal): String {
    val stripped = bd.stripTrailingZeros()
    return stripped.toPlainString()
}

@Composable
fun CalcButton(
    text: String,
    modifier: Modifier = Modifier,
    isOperator: Boolean = false,
    isSpecial: Boolean = false,
    isPrimaryAction: Boolean = false,
    onClick: () -> Unit,
) {
    val bgColor = when {
        isPrimaryAction -> SecondaryContainerGold
        isOperator -> PrimaryContainerNavy
        isSpecial -> SurfaceContainerLow
        else -> SurfaceLowest
    }

    val textColor = when {
        isPrimaryAction -> PrimaryContainerNavy
        isOperator -> SecondaryContainerGold
        isSpecial -> TextOnSurface
        else -> TextOnSurface
    }

    Surface(
        modifier = modifier
            .heightIn(min = 50.dp)
            .aspectRatio(1.25f)
            .clip(RoundedCornerShape(12.dp))
            .clickable { onClick() },
        color = bgColor,
        shape = RoundedCornerShape(12.dp),
        shadowElevation = 2.dp,
    ) {
        Box(
            modifier = Modifier.fillMaxSize(),
            contentAlignment = Alignment.Center,
        ) {
            Text(
                text = text,
                color = textColor,
                fontSize = 22.sp,
                fontWeight = if (isOperator || isPrimaryAction) FontWeight.Bold else FontWeight.Medium,
            )
        }
    }
}

@Composable
fun CalcIconButton(
    icon: androidx.compose.ui.graphics.vector.ImageVector,
    modifier: Modifier = Modifier,
    isSpecial: Boolean = false,
    onClick: () -> Unit,
) {
    Surface(
        modifier = modifier
            .heightIn(min = 50.dp)
            .aspectRatio(1.25f)
            .clip(RoundedCornerShape(12.dp))
            .clickable { onClick() },
        color = if (isSpecial) SurfaceContainerLow else SurfaceLowest,
        shape = RoundedCornerShape(12.dp),
        shadowElevation = 2.dp,
    ) {
        Box(
            modifier = Modifier.fillMaxSize(),
            contentAlignment = Alignment.Center,
        ) {
            Icon(
                imageVector = icon,
                contentDescription = "Backspace",
                tint = TextOnSurface,
            )
        }
    }
}
