/**
 * Author:      Samuel Theytaz
 * Created:     15.12.2026
 * Modified:    15.12.2026
 * Description: Unit tests of the backtest results, checks how each value is displayed
 */

import { describe, it, expect } from 'vitest'
import { mount } from '@vue/test-utils'
import BacktestResults from '../BacktestResults.vue'

// Same fields as the answer of POST /backtest
const result = {
  annualized_return: 6.8123,
  sharpe_ratio: 0.4,
  max_drawdown: -38.62,
  positive_months: 76,
  negative_months: 56,
  positive_months_ratio: 57.58,
}

function showResults(values) {
  return mount(BacktestResults, { props: { result: values } }).text()
}

describe('BacktestResults', () => {
  it('shows the annualized return in percent', () => {
    expect(showResults(result)).toContain('+6.8 %')
  })

  it('shows the Sharpe ratio with 2 decimals', () => {
    expect(showResults(result)).toContain('0.40')
  })

  it('shows the max drawdown in percent', () => {
    expect(showResults(result)).toContain('-38.6 %')
  })

  it('shows the positive and negative months', () => {
    const text = showResults(result)

    expect(text).toContain('76 / 56')
    expect(text).toContain('58 % de mois positifs')
  })
})
