/**
 * Author:      Samuel Theytaz
 * Created:     15.12.2026
 * Modified:    15.12.2026
 * Description: Unit tests of the backtest page, the results only appear after a click on the button
 */

import { describe, it, expect, vi } from 'vitest'
import { mount, flushPromises } from '@vue/test-utils'
import BacktestView from '../BacktestView.vue'
import BacktestResults from '@/components/BacktestResults.vue'
import { runBacktest } from '@/services/api'

// The real backend is not called during the tests
vi.mock('@/services/api', () => ({
  runBacktest: vi.fn(),
}))

describe('BacktestView', () => {
  it('shows no results before the click', () => {
    const wrapper = mount(BacktestView)

    expect(wrapper.findComponent(BacktestResults).exists()).toBe(false)
  })

  it('shows the results after a click on the button', async () => {
    runBacktest.mockResolvedValue({
      annualized_return: 6.8,
      sharpe_ratio: 0.47,
      max_drawdown: -38.62,
      positive_months: 76,
      negative_months: 56,
      positive_months_ratio: 57.58,
    })
    const wrapper = mount(BacktestView)

    await wrapper.find('button').trigger('click')
    await flushPromises()

    expect(runBacktest).toHaveBeenCalledOnce()
    expect(wrapper.findComponent(BacktestResults).exists()).toBe(true)
  })
})
