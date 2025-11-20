/**
 * Drawing utilities for rack visualization
 * Adapted from calculator_pallet.js and calculator_shelf.js
 * Converts jQuery-based code to native DOM API
 */

/**
 * Format number with thousands separator and decimal point
 */
export function numberFormat(number, cfg = {}) {
  function objMerge(objFirst, objSecond) {
    const objReturn = {}
    for (const key in objFirst) {
      if (typeof objSecond[key] !== 'undefined') {
        objReturn[key] = objSecond[key]
      } else {
        objReturn[key] = objFirst[key]
      }
    }
    return objReturn
  }

  function thousandsSep(num, sep) {
    if (num.length <= 3) return num
    const count = num.length
    let numParser = ''
    let countDigits = 0
    for (let p = count - 1; p >= 0; p--) {
      const numDigit = num.substr(p, 1)
      if (countDigits % 3 === 0 && countDigits !== 0 && !isNaN(parseFloat(numDigit))) {
        numParser = sep + numParser
      }
      numParser = numDigit + numParser
      countDigits++
    }
    return numParser
  }

  if (typeof number !== 'number') {
    number = parseFloat(number)
    if (isNaN(number)) return false
  }

  const cfgDefault = {
    before: '',
    after: '',
    decimals: 2,
    dec_point: '.',
    thousands_sep: ',',
  }

  const finalCfg = cfg && typeof cfg === 'object' ? objMerge(cfgDefault, cfg) : cfgDefault

  let formattedNumber = number.toFixed(finalCfg.decimals)
  if (formattedNumber.indexOf('.') !== -1) {
    const numberArr = formattedNumber.split('.')
    formattedNumber = thousandsSep(numberArr[0], finalCfg.thousands_sep) + finalCfg.dec_point + numberArr[1]
  } else {
    formattedNumber = thousandsSep(formattedNumber, finalCfg.thousands_sep)
  }

  return finalCfg.before + formattedNumber + finalCfg.after
}

/**
 * Draw dimension lines and labels on an element
 * Adapted from jQuery to native DOM
 */
export function drawDimensions(
  element,
  top,
  right,
  bottom,
  left,
  indentTop,
  indentRight,
  indentBottom,
  indentLeft,
  labelTop,
  labelRight,
  labelBottom,
  labelLeft
) {
  const elementWidth = element.offsetWidth || element.clientWidth
  const elementHeight = element.offsetHeight || element.clientHeight

  function createElement(className, styles) {
    const div = document.createElement('div')
    div.className = className
    Object.assign(div.style, styles)
    return div
  }

  if (top) {
    element.appendChild(
      createElement('verticaldimensionline', {
        position: 'absolute',
        top: '0px',
        left: '0px',
        height: `${indentTop + 2}px`,
        marginTop: `-${indentTop}px`,
      })
    )
    element.appendChild(
      createElement('verticaldimensionline', {
        position: 'absolute',
        top: '0px',
        left: `${elementWidth - 2}px`,
        height: `${indentTop + 2}px`,
        marginTop: `-${indentTop}px`,
      })
    )
    element.appendChild(
      createElement('horizontaldimensionline', {
        position: 'absolute',
        top: '0px',
        left: '2px',
        width: `${elementWidth - 2}px`,
        marginTop: `-${indentTop - 3}px`,
      })
    )
    element.appendChild(
      createElement('horizontaldimensionlable', {
        position: 'absolute',
        top: '0px',
        left: `${elementWidth / 2 - 5}px`,
        marginTop: `-${indentTop + 11}px`,
        fontSize: '13px',
      })
    )
    const labelTopEl = element.lastElementChild
    if (labelTopEl) labelTopEl.textContent = labelTop

    element.appendChild(
      createElement('arrowleft', {
        position: 'absolute',
        top: '0px',
        left: '0px',
        marginTop: `-${indentTop - 0}px`,
      })
    )
    element.appendChild(
      createElement('arrowright', {
        position: 'absolute',
        top: '0px',
        left: `${elementWidth - 12}px`,
        marginTop: `-${indentTop - 0}px`,
      })
    )
  }

  if (left) {
    element.appendChild(
      createElement('verticaldimensionline', {
        position: 'absolute',
        top: '2px',
        left: '0px',
        height: `${elementHeight - 4}px`,
        marginLeft: `-${indentLeft - 3}px`,
      })
    )
    element.appendChild(
      createElement('horizontaldimensionline', {
        position: 'absolute',
        top: '0px',
        left: '0px',
        width: `${indentLeft + 2}px`,
        marginLeft: `-${indentLeft}px`,
      })
    )
    element.appendChild(
      createElement('horizontaldimensionline', {
        position: 'absolute',
        top: `${elementHeight - 2}px`,
        left: '0px',
        width: `${indentLeft + 2}px`,
        marginLeft: `-${indentLeft}px`,
      })
    )
    element.appendChild(
      createElement('verticaldimensionlable', {
        position: 'absolute',
        top: `${elementHeight / 2 - 5}px`,
        left: '0px',
        marginLeft: `-${indentLeft + 18}px`,
        fontSize: '13px',
      })
    )
    const labelLeftEl = element.lastElementChild
    if (labelLeftEl) labelLeftEl.textContent = labelLeft

    element.appendChild(
      createElement('arrowtop', {
        position: 'absolute',
        top: '0px',
        left: '0px',
        marginLeft: `-${indentLeft - 0}px`,
      })
    )
    element.appendChild(
      createElement('arrowbottom', {
        position: 'absolute',
        top: `${elementHeight - 12}px`,
        left: '0px',
        marginLeft: `-${indentLeft - 0}px`,
      })
    )
  }

  if (right) {
    element.appendChild(
      createElement('verticaldimensionline', {
        position: 'absolute',
        top: '2px',
        right: '0px',
        height: `${elementHeight - 4}px`,
        marginRight: `-${indentRight - 3}px`,
      })
    )
    element.appendChild(
      createElement('horizontaldimensionline', {
        position: 'absolute',
        top: '0px',
        right: '0px',
        width: `${indentRight + 2}px`,
        marginRight: `-${indentRight}px`,
      })
    )
    element.appendChild(
      createElement('horizontaldimensionline', {
        position: 'absolute',
        top: `${elementHeight - 2}px`,
        right: '0px',
        width: `${indentRight + 2}px`,
        marginRight: `-${indentRight}px`,
      })
    )
    element.appendChild(
      createElement('verticaldimensionlable', {
        position: 'absolute',
        top: `${elementHeight / 2 - 5}px`,
        right: '0px',
        marginRight: `-${indentRight + 1}px`,
        fontSize: '13px',
      })
    )
    const labelRightEl = element.lastElementChild
    if (labelRightEl) labelRightEl.textContent = labelRight

    element.appendChild(
      createElement('arrowtop', {
        position: 'absolute',
        top: '0px',
        right: '0px',
        marginRight: `-${indentRight + 1}px`,
      })
    )
    element.appendChild(
      createElement('arrowbottom', {
        position: 'absolute',
        top: `${elementHeight - 12}px`,
        right: '0px',
        marginRight: `-${indentRight + 1}px`,
      })
    )
  }

  if (bottom) {
    element.appendChild(
      createElement('verticaldimensionline', {
        position: 'absolute',
        bottom: '0px',
        left: '0px',
        height: `${indentBottom + 2}px`,
        marginBottom: `-${indentBottom}px`,
      })
    )
    element.appendChild(
      createElement('verticaldimensionline', {
        position: 'absolute',
        bottom: '0px',
        left: `${elementWidth - 2}px`,
        height: `${indentBottom + 2}px`,
        marginBottom: `-${indentBottom}px`,
      })
    )
    element.appendChild(
      createElement('horizontaldimensionline', {
        position: 'absolute',
        bottom: '0px',
        left: '2px',
        width: `${elementWidth - 2}px`,
        marginBottom: `-${indentBottom - 3}px`,
      })
    )
    element.appendChild(
      createElement('horizontaldimensionlable', {
        position: 'absolute',
        bottom: '0px',
        left: `${elementWidth / 2 - 5}px`,
        marginBottom: `-${indentBottom - 4}px`,
        fontSize: '13px',
      })
    )
    const labelBottomEl = element.lastElementChild
    if (labelBottomEl) labelBottomEl.textContent = labelBottom

    element.appendChild(
      createElement('arrowleft', {
        position: 'absolute',
        bottom: '0px',
        left: '0px',
        marginBottom: `-${indentBottom + 1}px`,
      })
    )
    element.appendChild(
      createElement('arrowright', {
        position: 'absolute',
        bottom: '0px',
        left: `${elementWidth - 12}px`,
        marginBottom: `-${indentBottom + 1}px`,
      })
    )
  }
}

/**
 * Create a pallet rack element (top view)
 */
function createPalletRackElement(container, x, y, stellId, stellWidth, stellHeight, stellrealWidth, stellrealHeight) {
  const element = document.createElement('div')
  element.className = 'stellag'
  element.id = `stellag${stellId}`
  element.style.position = 'absolute'
  element.style.width = `${stellWidth}px`
  element.style.height = `${stellHeight}px`
  element.style.top = `${y}px`
  element.style.left = `${x}px`
  element.style.backgroundSize = `${stellWidth}px ${stellHeight}px`
  element.style.display = 'block'
  container.appendChild(element)
  return element
}

/**
 * Create a shelf rack element (top view)
 */
function createShelfRackElement(container, x, y, stellId, stellWidth, stellHeight, stellrealWidth, stellrealHeight) {
  const aspectRatio = stellWidth / stellrealWidth

  // Main shelf element
  const mainElement = document.createElement('div')
  mainElement.className = 'shelfstellag'
  mainElement.id = `shelfstellag${stellId}`
  mainElement.style.position = 'absolute'
  mainElement.style.width = `${stellWidth}px`
  mainElement.style.height = `${stellHeight}px`
  mainElement.style.top = `${y}px`
  mainElement.style.left = `${x}px`
  mainElement.style.backgroundSize = `${stellWidth - 0.3}px ${stellHeight - 0.3}px`
  mainElement.style.display = 'block'
  container.appendChild(mainElement)

  // Beams
  const beams = ['top', 'left', 'right', 'bottom']
  beams.forEach((beam) => {
    const beamEl = document.createElement('div')
    beamEl.className = `shelfstellag${beam}beam`
    beamEl.id = `shelfstellag${beam}beam${stellId}`
    beamEl.style.position = 'absolute'
    beamEl.style.width = `${stellWidth}px`
    beamEl.style.height = `${stellHeight}px`
    beamEl.style.top = `${y}px`
    beamEl.style.left = `${x}px`
    beamEl.style.display = 'block'

    if (beam === 'top' || beam === 'bottom') {
      beamEl.style.backgroundSize = `${stellWidth - 0.3}px ${25 * aspectRatio}px`
    } else {
      beamEl.style.backgroundSize = `${25 * aspectRatio}px ${stellHeight - 0.3}px`
    }

    container.appendChild(beamEl)
  })

  return mainElement
}

/**
 * Place pallet racks in top view
 * Simplified version - places racks based on data
 */
export function placePalletRacksTopView(container, rackData, options = {}) {
  // Clear existing racks
  const existing = container.querySelectorAll('.stellag')
  existing.forEach((el) => el.remove())

  const {
    depth_mm = 1200,
    sections = [],
    firespace = 100,
    operationcorridor = 2000,
    exparea = 0,
    length_mm = 10000,
    width_mm = 5000,
  } = rackData

  const {
    containerWidth = 600,
    containerHeight = 400,
  } = options

  // Calculate total length from sections
  const totalLength = sections.reduce((sum, s) => sum + (s.length_mm || 0) * (s.qty || 1), 0) || length_mm

  // Calculate aspect ratio
  const aspectRatio = Math.min(
    containerWidth / totalLength,
    containerHeight / width_mm
  )

  const windowWidth = totalLength * aspectRatio
  const windowHeight = width_mm * aspectRatio

  // Set container size
  container.style.width = `${windowWidth}px`
  container.style.height = `${windowHeight}px`
  container.style.position = 'relative'
  container.style.overflow = 'auto'

  // Calculate rack dimensions
  const stellrealWidth = depth_mm
  const stellrealHeight = 2800 // Default pallet height

  const stellWidth = aspectRatio * stellrealWidth
  const stellHeight = aspectRatio * stellrealHeight

  const firespaceHeight = firespace * aspectRatio
  const operationCorridorHeight = operationcorridor * aspectRatio
  const narrowSpace = 100 * aspectRatio
  const expareaWidth = (exparea / 100) * totalLength * aspectRatio

  let stellId = 1
  let x = firespaceHeight
  let y = firespaceHeight

  const accessibleWidth = windowWidth - expareaWidth - stellWidth - 100 * aspectRatio
  const accessibleHeight = windowHeight - stellHeight - 100 * aspectRatio - operationCorridorHeight

  // Place racks based on sections
  sections.forEach((section) => {
    const sectionLength = (section.length_mm || 0) * aspectRatio
    const sectionQty = section.qty || 1
    const racksPerSection = Math.floor(sectionLength / stellWidth) || 1

    for (let i = 0; i < sectionQty; i++) {
      for (let j = 0; j < racksPerSection; j++) {
        if (x + stellWidth <= accessibleWidth && y + stellHeight <= accessibleHeight) {
          createPalletRackElement(container, x, y, stellId, stellWidth, stellHeight, stellrealWidth, stellrealHeight)
          stellId++
          x += stellWidth - 78 * aspectRatio
        } else {
          break
        }
      }
    }

    // Move to next row if needed
    if (x + stellWidth > accessibleWidth) {
      if (stellId % 2 === 0) {
        y += stellHeight + operationCorridorHeight
      } else {
        y += stellHeight + narrowSpace
      }
      x = firespaceHeight
    }
  })

  // Draw dimensions
  if (windowWidth > 0 && windowHeight > 0) {
    drawDimensions(
      container,
      0,
      1,
      1,
      0,
      0,
      500 * aspectRatio + 30,
      500 * aspectRatio + 40,
      0,
      '',
      width_mm,
      totalLength,
      ''
    )
  }

  return stellId - 1
}

/**
 * Place shelf racks in top view
 */
export function placeShelfRacksTopView(container, rackData, options = {}) {
  // Clear existing racks
  const existing = container.querySelectorAll('.shelfstellag, .shelfstellagleftbeam, .shelfstellagtopbeam, .shelfstellagbottombeam, .shelfstellagrightbeam')
  existing.forEach((el) => el.remove())

  const {
    depth_mm = 500,
    sections = [],
    firespace = 100,
    operationcorridor = 2000,
    exparea = 0,
    length_mm = 10000,
    width_mm = 5000,
  } = rackData

  const {
    containerWidth = 600,
    containerHeight = 400,
  } = options

  // Calculate total length from sections
  const totalLength = sections.reduce((sum, s) => sum + (s.length_mm || 0) * (s.qty || 1), 0) || length_mm

  // Calculate aspect ratio
  const aspectRatio = Math.min(
    containerWidth / totalLength,
    containerHeight / width_mm
  )

  const windowWidth = totalLength * aspectRatio
  const windowHeight = width_mm * aspectRatio

  // Set container size
  container.style.width = `${windowWidth}px`
  container.style.height = `${windowHeight}px`
  container.style.position = 'relative'
  container.style.overflow = 'auto'

  // Calculate rack dimensions
  const stellrealWidth = depth_mm
  const stellrealHeight = 1000 // Default shelf height

  const stellWidth = aspectRatio * stellrealWidth
  const stellHeight = aspectRatio * stellrealHeight

  const firespaceHeight = firespace * aspectRatio
  const operationCorridorHeight = operationcorridor * aspectRatio
  const narrowSpace = 50 * aspectRatio
  const expareaWidth = (exparea / 100) * totalLength * aspectRatio

  let stellId = 1
  let x = firespaceHeight
  let y = firespaceHeight

  const accessibleWidth = windowWidth - expareaWidth - stellWidth - 100 * aspectRatio
  const accessibleHeight = windowHeight - stellHeight - 100 * aspectRatio - operationCorridorHeight

  // Place racks based on sections
  sections.forEach((section) => {
    const sectionLength = (section.length_mm || 0) * aspectRatio
    const sectionQty = section.qty || 1
    const racksPerSection = Math.floor(sectionLength / stellWidth) || 1

    for (let i = 0; i < sectionQty; i++) {
      for (let j = 0; j < racksPerSection; j++) {
        if (x + stellWidth <= accessibleWidth && y + stellHeight <= accessibleHeight) {
          createShelfRackElement(container, x, y, stellId, stellWidth, stellHeight, stellrealWidth, stellrealHeight)
          stellId++
          x += stellWidth - 25 * aspectRatio
        } else {
          break
        }
      }
    }

    // Move to next row if needed
    if (x + stellWidth > accessibleWidth) {
      if (stellId % 2 === 0) {
        y += stellHeight + narrowSpace
      } else {
        y += stellHeight + operationCorridorHeight
      }
      x = firespaceHeight
    }
  })

  // Draw dimensions
  if (windowWidth > 0 && windowHeight > 0) {
    drawDimensions(
      container,
      0,
      1,
      1,
      0,
      0,
      500 * aspectRatio + 30,
      500 * aspectRatio + 30,
      0,
      '',
      width_mm,
      totalLength,
      ''
    )
  }

  return stellId - 1
}

/**
 * Place racks in front view (simplified)
 * This is a placeholder - full implementation would require more complex logic
 */
export function placeRacksFrontView(container, rackData, options = {}) {
  // Clear existing elements
  const existing = container.querySelectorAll('.stellag-front, .stellag-front-last, .stellag-front-beam-bottom, .stellag-front-beam-top, .sfd, .verticalbeam, .shelf-stellag-front-beam-top, .shelfverticalbeam')
  existing.forEach((el) => el.remove())

  const {
    upright_height = 5000,
    depth_mm = 1200,
    sections = [],
    cargo_height = 2000,
  } = rackData

  const {
    containerWidth = 1088,
    containerHeight = 400,
  } = options

  // Calculate aspect ratio
  const realWidth = rackData.kind === 'SHELF' ? 8800 : 17000
  const aspectRatio = containerHeight / upright_height

  const windowFrontHeight = upright_height * aspectRatio

  // Set container size
  container.style.width = `${containerWidth}px`
  container.style.height = `${windowFrontHeight}px`
  container.style.position = 'relative'

  // Calculate rack dimensions
  const stellrealWidth = depth_mm
  const stellrealHeight = cargo_height + 100

  const stellWidth = aspectRatio * stellrealWidth
  const stellHeight = aspectRatio * stellrealHeight

  let y = windowFrontHeight - stellHeight
  const x = containerWidth / 2 - 1.5 * stellWidth

  let floorId = 1
  const maxRow = Math.floor(upright_height / (stellrealHeight + 150))

  // Place front view elements (simplified)
  for (let i = 0; i < maxRow && i < 5; i++) {
    // Create front view element placeholder
    const frontEl = document.createElement('div')
    frontEl.className = rackData.kind === 'SHELF' ? 'shelf-stellag-front-beam-top' : 'stellag-front-beam-top'
    frontEl.id = `${rackData.kind === 'SHELF' ? 'shelf-' : ''}stellag-front-beam-top${floorId}`
    frontEl.style.position = 'absolute'
    frontEl.style.width = `${stellWidth}px`
    frontEl.style.height = `${stellHeight}px`
    frontEl.style.top = `${y}px`
    frontEl.style.left = `${x}px`
    frontEl.style.display = 'block'
    frontEl.style.border = '1px solid #ccc'
    frontEl.style.backgroundColor = rackData.kind === 'SHELF' ? '#e8f4f8' : '#f0f0f0'
    container.appendChild(frontEl)

    floorId++
    y -= stellHeight
  }

  // Draw dimensions
  drawDimensions(
    container,
    0,
    1,
    0,
    0,
    0,
    40,
    0,
    0,
    '',
    upright_height,
    '',
    ''
  )

  return maxRow
}

