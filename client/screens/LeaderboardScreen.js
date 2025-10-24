import React, { useEffect, useState } from 'react';
import { View, Text, FlatList, StyleSheet } from 'react-native';
import { getLeaderboard } from '../services/api';

export default function LeaderboardScreen() {
  const [rows, setRows] = useState([]);
  useEffect(() => {
    (async () => {
      const data = await getLeaderboard();
      setRows(data);
    })();
  }, []);
  return (
    <View style={styles.container}>
      <Text style={styles.title}>Leaderboard</Text>
      <FlatList data={rows} keyExtractor={(it) => it.user_id.toString()} renderItem={({item}) => (
        <View style={styles.row}><Text style={styles.nick}>{item.user_id}</Text><Text style={styles.score}>{item.score}</Text></View>
      )} />
    </View>
  );
}
const styles = StyleSheet.create({
  container: {flex:1, backgroundColor:'#0f1724', padding:16},
  title: {color:'#fff', fontSize:20, marginBottom:8},
  row: {flexDirection:'row', justifyContent:'space-between', padding:12, borderBottomWidth:1, borderColor:'#0b1220'},
  nick: {color:'#fff'}, score:{color:'#00ff99'}
});
