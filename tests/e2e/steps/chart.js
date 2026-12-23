// What a drawn report chart holds, read from the chart itself.
import { expect } from '@playwright/test';

export async function drawn(widget) {
  const chart = widget.locator('.report-chart');
  await expect(chart.locator('canvas')).toBeVisible();

  return chart.evaluate(async (element) => {
    const url = new URL('assets/vendor/echarts/echarts.esm.min.js', element.ownerDocument.baseURI).href;
    const { getInstanceByDom } = await import(url);
    const { xAxis, series, legend } = getInstanceByDom(element).getOption();

    return { labels: xAxis[0].data, series, selected: legend[0].selected };
  });
}
