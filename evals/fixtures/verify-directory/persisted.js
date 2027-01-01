(async () => {
  for (let count = 0; count < 60 && !document.querySelector('li'); count++) {
    await new Promise(resolve => setTimeout(resolve, 50))
  }
  const actual = document.querySelector('li')?.innerText
  if (actual !== 'Atlas revised') throw Error('Expected Atlas revised after reload, got ' + actual)
  return actual
})()
