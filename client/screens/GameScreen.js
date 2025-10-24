import React, { useState, useEffect } from 'react';
import { View, Text, TouchableOpacity, StyleSheet } from 'react-native';
import { createWs } from '../services/ws';

export default function GameScreen({ route, navigation }) {
  const { roomId } = route.params;
  const [board, setBoard] = useState(Array(9).fill(null));
  const [turn, setTurn] = useState('X');
  const [you, setYou] = useState(null);
  const [ws, setWs] = useState(null);

  useEffect(() => {
    const token = global.token;
    const socket = createWs(roomId, token, onMessage, onClose);
    setWs(socket);
    return () => socket && socket.close();
  }, []);

  function onMessage(msg) {
    if (msg.type === 'state') {
      setBoard(msg.board.map(x => x === null ? null : x));
      setTurn(msg.turn);
      if (msg.you) setYou(msg.you);
    } else if (msg.type === 'result') {
      navigation.replace('Result', { result: msg.result });
    }
  }

  function onClose() {
    console.log("ws closed");
  }

  function makeMove(idx) {
    // local UI: do not accept if not your turn; server will validate
    if (!you || turn !== you) {
      return;
    }
    if (board[idx]) return;
    ws && ws.send(JSON.stringify({ type: 'move', position: idx }));
  }

  return (
    <View style={styles.container}>
      <Text style={styles.title}>Room: {roomId}</Text>
      <View style={styles.board}>
        {board.map((c, i) => (
          <TouchableOpacity key={i} style={styles.cell} onPress={() => makeMove(i)}>
            <Text style={styles.cellText}>{c || ''}</Text>
          </TouchableOpacity>
        ))}
      </View>
      <Text style={styles.info}>Turn: {turn} — You: {you}</Text>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {flex:1, padding:16, backgroundColor:'#0f1724'},
  title: {color:'#fff', fontSize:16, marginBottom:8},
  board: {flexDirection:'row', flexWrap:'wrap', width:300, height:300},
  cell: {width:100, height:100, alignItems:'center', justifyContent:'center', borderWidth:1, borderColor:'#374151'},
  cellText: {fontSize:40, color:'#fff'},
  info: {color:'#fff', marginTop:12}
});
