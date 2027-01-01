(async () => {
  const get = selector => document.querySelector(selector)
  const check = (actual, expected) => {
    if (actual !== expected) throw Error(`Expected ${expected}, got ${actual}`)
  }
  const input = (selector, value) => {
    get(selector).value = value
    get(selector).dispatchEvent(new Event('input', { bubbles: true }))
  }
  const click = selector => get(selector).click()
  const status = () => get('[role=status]').innerText
  const wait = async expected => {
    for (let count = 0; count < 50 && status() !== expected; count++) {
      await new Promise(resolve => setTimeout(resolve, 50))
    }
    check(status(), expected)
  }
  input('[name=user]', 'invalid')
  click('#login button')
  check(status(), 'Unknown user')
  input('[name=user]', 'demo')
  click('#login button')
  if (location.search.includes('offline')) {
    await wait('Unable to load. Retry.')
    click('#retry')
  }
  await wait('Ready')
  click('#next')
  check(get('ul').innerText, 'Orion')
  input('#query', 'nov')
  check(get('ul').innerText, 'Nova')
  input('#query', '')
  get('#category').value = 'Design'
  get('#category').dispatchEvent(new Event('change'))
  check(get('ul').innerText, 'Atlas')
  click('#edit button')
  check(status(), 'Name required')
  input('[name=title]', 'Atlas revised')
  click('#edit button')
  check(status(), 'Saved')
  check(get('ul').innerText, 'Atlas revised')
  return 'Saved Atlas revised'
})()
