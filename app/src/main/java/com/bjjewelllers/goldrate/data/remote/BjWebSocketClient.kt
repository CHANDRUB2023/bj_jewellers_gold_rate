package com.bjjewelllers.goldrate.data.remote

import android.util.Log
import com.google.gson.Gson
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.Job
import kotlinx.coroutines.delay
import kotlinx.coroutines.isActive
import kotlinx.coroutines.launch
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.Response
import okhttp3.WebSocket
import okhttp3.WebSocketListener

class BjWebSocketClient(
    private val client: OkHttpClient,
    private val onMessageReceived: (MarketWebSocketMessage) -> Unit,
    private val onConnectionChanged: (Boolean) -> Unit,
) {
    private val tag = "BjWebSocketClient"
    private val gson = Gson()
    private val scope = CoroutineScope(Dispatchers.IO + Job())

    private var webSocket: WebSocket? = null
    private var isConnected = false
    private var isClosedIntentionally = false
    private var reconnectAttempt = 0

    fun connect(httpBaseUrl: String) {
        isClosedIntentionally = false
        val wsUrl = httpBaseUrl
            .replace("https://", "wss://")
            .replace("http://", "ws://")
            .trimEnd('/') + "/ws/markets"

        Log.i(tag, "Connecting to WebSocket at $wsUrl")
        val request = Request.Builder().url(wsUrl).build()

        webSocket = client.newWebSocket(request, object : WebSocketListener() {
            override fun onOpen(ws: WebSocket, response: Response) {
                Log.i(tag, "WebSocket connection established!")
                isConnected = true
                reconnectAttempt = 0
                onConnectionChanged(true)
            }

            override fun onMessage(ws: WebSocket, text: String) {
                try {
                    val msg = gson.fromJson(text, MarketWebSocketMessage::class.java)
                    if (msg != null) {
                        onMessageReceived(msg)
                    }
                } catch (e: Exception) {
                    Log.w(tag, "Failed to parse WS message: ${e.message}")
                }
            }

            override fun onClosing(ws: WebSocket, code: Int, reason: String) {
                Log.i(tag, "WebSocket closing: $code / $reason")
                isConnected = false
                onConnectionChanged(false)
            }

            override fun onClosed(ws: WebSocket, code: Int, reason: String) {
                Log.i(tag, "WebSocket closed: $code / $reason")
                isConnected = false
                onConnectionChanged(false)
                scheduleReconnect(httpBaseUrl)
            }

            override fun onFailure(ws: WebSocket, t: Throwable, response: Response?) {
                Log.w(tag, "WebSocket failure: ${t.message}")
                isConnected = false
                onConnectionChanged(false)
                scheduleReconnect(httpBaseUrl)
            }
        })
    }

    private fun scheduleReconnect(httpBaseUrl: String) {
        if (isClosedIntentionally) return
        reconnectAttempt++
        val backoffSec = (reconnectAttempt * 2).coerceAtMost(30)
        Log.i(tag, "Scheduling WS reconnect in ${backoffSec}s (attempt #$reconnectAttempt)")
        scope.launch {
            delay(backoffSec * 1000L)
            if (!isClosedIntentionally && !isConnected && isActive) {
                connect(httpBaseUrl)
            }
        }
    }

    fun disconnect() {
        isClosedIntentionally = true
        webSocket?.close(1000, "App closed")
        webSocket = null
        isConnected = false
        onConnectionChanged(false)
    }

    fun isCurrentlyConnected(): Boolean = isConnected
}
