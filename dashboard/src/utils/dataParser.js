// dataParser.js
// Utility to process data like Pandas does in the python script.

// Calculate Pearson correlation coefficient
const calcCorrelation = (x, y) => {
  const n = x.length;
  if (n === 0) return 0;
  
  const sumX = x.reduce((a, b) => a + b, 0);
  const sumY = y.reduce((a, b) => a + b, 0);
  
  const sumXY = x.reduce((sum, xi, i) => sum + xi * y[i], 0);
  const sumX2 = x.reduce((sum, xi) => sum + xi * xi, 0);
  const sumY2 = y.reduce((sum, yi) => sum + yi * yi, 0);
  
  const numerator = (n * sumXY) - (sumX * sumY);
  const denominator = Math.sqrt(((n * sumX2) - (sumX * sumX)) * ((n * sumY2) - (sumY * sumY)));
  
  return denominator === 0 ? 0 : numerator / denominator;
};

export const processData = (data) => {
  // Assuming standard Kaggle Student Performance columns
  const validData = data.filter(row => 
    row['math score'] !== undefined && 
    row['reading score'] !== undefined && 
    row['writing score'] !== undefined
  );

  // 1. Group by Gender
  const genderMap = {};
  validData.forEach(row => {
    const g = row['gender'] || 'Unknown';
    if (!genderMap[g]) {
      genderMap[g] = { gender: g, math: 0, reading: 0, writing: 0, count: 0 };
    }
    genderMap[g].math += Number(row['math score']) || 0;
    genderMap[g].reading += Number(row['reading score']) || 0;
    genderMap[g].writing += Number(row['writing score']) || 0;
    genderMap[g].count += 1;
  });

  const genderAverages = Object.values(genderMap).map(g => ({
    name: g.gender,
    'Math': Math.round(g.math / g.count),
    'Reading': Math.round(g.reading / g.count),
    'Writing': Math.round(g.writing / g.count)
  }));

  // 2. Group by Race/Ethnicity
  const raceMap = {};
  validData.forEach(row => {
    const r = row['race/ethnicity'] || 'Unknown';
    if (!raceMap[r]) {
      raceMap[r] = { race: r, math: 0, reading: 0, writing: 0, count: 0 };
    }
    raceMap[r].math += Number(row['math score']) || 0;
    raceMap[r].reading += Number(row['reading score']) || 0;
    raceMap[r].writing += Number(row['writing score']) || 0;
    raceMap[r].count += 1;
  });

  const raceAverages = Object.values(raceMap)
    .sort((a,b) => a.race.localeCompare(b.race))
    .map(g => ({
      name: g.race,
      'Math': Math.round(g.math / g.count),
      'Reading': Math.round(g.reading / g.count),
      'Writing': Math.round(g.writing / g.count)
    }));

  // 3. Distribution Setup (Histogram bins for math score)
  const mathScores = validData.map(d => Number(d['math score']) || 0);
  const bins = Array(10).fill(0);
  mathScores.forEach(score => {
    const binIndex = Math.min(Math.floor(score / 10), 9);
    bins[binIndex] += 1;
  });
  
  const distributionData = bins.map((count, i) => ({
    range: `${i*10}-${(i*10)+9}`,
    count: count
  }));

  // 4. Correlation
  const readingScores = validData.map(d => Number(d['reading score']) || 0);
  const writingScores = validData.map(d => Number(d['writing score']) || 0);
  
  const corrData = [
    { name: 'Math to Reading', value: calcCorrelation(mathScores, readingScores) },
    { name: 'Math to Writing', value: calcCorrelation(mathScores, writingScores) },
    { name: 'Reading to Writing', value: calcCorrelation(readingScores, writingScores) },
  ];

  return {
    genderData: genderAverages,
    raceData: raceAverages,
    distributionData,
    corrData,
    totalRecords: validData.length
  };
};
