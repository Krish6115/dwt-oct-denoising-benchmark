# Final Experiment Summary
**Dataset Coverage:** 17 datasets
**Total Experiments:** Track A = 4964, Track B = 40256
**Total Errors:** Track A = 0, Track B = 0

## Aggregate Statistics
### Track A (Real OCT)
|        |    PSNR |   SSIM |    MSE |    CNR |     ENL |   edge_preservation |
|:-------|--------:|-------:|-------:|-------:|--------:|--------------------:|
| mean   | 19.5023 | 0.2637 | 0.0268 | 0.501  |  7.3604 |              0.18   |
| median | 19.4703 | 0.1815 | 0.0113 | 0.4503 |  6.0514 |              0.1287 |
| std    |  5.8976 | 0.2079 | 0.0362 | 0.3313 |  5.8038 |              0.1869 |
| min    |  8.282  | 0.001  | 0.0009 | 0.0003 |  0.0006 |             -0.0974 |
| max    | 30.3628 | 0.7783 | 0.1485 | 1.4983 | 37.9987 |              0.657  |

### Track B (Synthetic Noise)
|        |    PSNR |   SSIM |    MSE |    CNR |     ENL |   edge_preservation |
|:-------|--------:|-------:|-------:|-------:|--------:|--------------------:|
| mean   | 27.8644 | 0.5587 | 0.0043 | 0.6443 | 12.3717 |              0.4661 |
| median | 29.5287 | 0.6226 | 0.0011 | 0.627  | 10.3803 |              0.481  |
| std    |  5.5927 | 0.2021 | 0.0091 | 0.3977 |  7.2091 |              0.2526 |
| min    |  7.6729 | 0.0096 | 0.0001 | 0.0117 |  0.3488 |             -0.0353 |
| max    | 42.3024 | 0.9592 | 0.1709 | 1.569  | 53.6048 |              0.9578 |

## Best Overall Configurations
### Track A (Real OCT)
- **Best PSNR:** db4 L4.0 soft sure (val: 30.3628)
- **Best SSIM:** sym8 L4.0 soft sure (val: 0.7783)
- **Best MSE:** db4 L4.0 soft sure (val: 0.0009)
- **Best CNR:** haar L4.0 soft visu (val: 1.4983)
- **Best ENL:** db2 L4.0 soft visu (val: 37.9987)

### Track B (By Noise Type)
#### gaussian
- **Best PSNR:** db8 L4.0 soft bayes (val: 42.3024)
- **Best SSIM:** db8 L4.0 soft bayes (val: 0.9592)
- **Best MSE:** db8 L4.0 soft bayes (val: 0.0001)

#### speckle
- **Best PSNR:** db8 L2.0 soft sure (val: 35.8455)
- **Best SSIM:** sym8 L4.0 soft bayes (val: 0.8601)
- **Best MSE:** db8 L2.0 soft sure (val: 0.0003)

#### poisson
- **Best PSNR:** db8 L4.0 soft bayes (val: 39.4363)
- **Best SSIM:** db8 L4.0 soft bayes (val: 0.9269)
- **Best MSE:** db8 L4.0 soft bayes (val: 0.0001)

#### salt_and_pepper
- **Best PSNR:** db8 L3.0 soft visu (val: 30.3127)
- **Best SSIM:** haar L1.0 hard bayes (val: 0.7583)
- **Best MSE:** db8 L3.0 soft visu (val: 0.0009)

## Generalization of db4/Level-3/Soft
- Did db4/L3/Soft win overall Track A PSNR? No
Review the best configurations above to see if it generalizes consistently across noise types and metrics.

