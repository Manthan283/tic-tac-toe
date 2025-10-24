import React from 'react';
import { View, Text, Button, StyleSheet } from 'react-native';

export default function ResultScreen({ route, navigation }) {
  const { result } = route.params;
  return (
    <View style={styles.container}>
      <Text style={styles.text}>Result: {result}</Text>
      <Button title="Play Again" onPress={() => navigation.replace('Matchmaking')} />
      <Button title="Leaderboard" onPress={() => navigation.navigate('Leaderboard')} />
    </View>
  );
}

const styles = StyleSheet.create({
  container: {flex:1, alignItems:'center', justifyContent:'center', backgroundColor:'#0f1724'},
  text: {color:'#fff', fontSize:24, marginBottom:12}
});
