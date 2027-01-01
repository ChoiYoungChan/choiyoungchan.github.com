---
title:  "유니티에서 사용하는 퀵 정렬(QuickSort) 핵심 정리"
excerpt: Unity에서 사용하는 퀵정렬(QuickSort)

categories:
  - Algorithm
tags:
  - [Algorithm, QuickSort, 퀵 정렬, 정렬]

toc: true
toc_sticky: true
 
date: 2022-04-23
last_modified_at: 2027-01-02
---

## 개요
퀵 정렬(Quick Sort)이란?
=> 분할 정복 알고리즘의 하나로, 평균적으로 매우 빠른 수행 속도를 자랑하는 정렬 방법<br> 

정렬하는 과정
1. 리스트 안의 한 요소를 선택한다. 이때 선택한 원로를 피벗(Pivot)이라한다.
2. 피벗을 기준으로 피벗보다 작은 요소들은 모두 피벗의 왼쪽으로, 큰 요소들은 오른쪽으로 옮겨진다.
3. 피벗을 제외한 왼쪽, 오른쪽 리스트를 위의 과정으로 다시 정렬한다.

<br>

![2022-04-23-QuickSort_006](https://user-images.githubusercontent.com/40765022/164965350-02f0ba7c-a474-47ca-89e0-7ccbbea38e0a.gif)<br>
(이미지 출처 : https://namu.wiki/w/%EC%A0%95%EB%A0%AC%20%EC%95%8C%EA%B3%A0%EB%A6%AC%EC%A6%98?from=%ED%80%B5%20%EC%A0%95%EB%A0%AC#s-2.2.3)
<br><br>

* 장점
  * 속도가 빠르다.
  * 제자리 분할 구현은 추가 배열을 필요로 하지 않지만 호출 스택이 필요하다.

*  단점
   * 피벗 선택에 따라 정렬된 입력 등에서 불균형 분할이 발생할 수 있다.
 <br>

## 중복 원소에서도 멈추는 퀵 정렬 구현

기존 Hoare 방식 스니펫은 피벗과 동일한 값에서 교환 후 포인터가 나아가지 않아 무한 반복할 수 있고 재귀 범위도 정확하지 않았다. 이를 세 구간 분할로 교체한다. lt 앞은 피벗보다 작고, lt~i 앞은 같으며, gt 뒤는 큰 값이라고 유지한다. 작은 구간부터 재귀 호출하고 큰 구간은 반복문으로 처리해 호출 스택을 제한한다.

![3-way partition의 구간 불변식](/assets/images/editorial/algorithm-quicksort-deep-dive.svg)

*< pivot → = pivot → > pivot*

~~~csharp
using System;
public static class QuickSorter {
    public static void Sort(int[] a,int lo,int hi) {
        while(lo<hi) {
            int pivot=a[lo+(hi-lo)/2];
            int lt=lo,i=lo,gt=hi;
            while(i<=gt) {
                if(a[i]<pivot) Swap(a,lt++,i++);
                else if(a[i]>pivot) Swap(a,i,gt--);
                else i++;
            }
            if(lt-lo<hi-gt) {
                Sort(a,lo,lt-1);lo=gt+1;
            } else {
                Sort(a,gt+1,hi);hi=lt-1;
            }
        }
    }
    static void Swap(int[] a,int i,int j) {
        int t=a[i];a[i]=a[j];a[j]=t;
    }
}
~~~

평균 시간 O(n log n), 최악 O(n²), 작은 구간 재귀로 스택 O(log n)을 유지한다. 모든 원소가 동일하면 한 번의 분할로 종료한다. 안정 정렬은 아니다. 실무에서는 일반적인 Array.Sort를 우선 사용하고 필요할 때 직접 구현을 검토한다. 무작위 입력, 정렬된 입력, 역순, 중복, 빈 배열, 음수를 비교 검증한다.
## Unity UI에 연결하기

입력 필드와 결과 Text를 연결하고 버튼 OnClick에 SortText를 등록한다. 매 요청마다 배열을 새로 만들므로 이전 결과가 누적되지 않는다. 위 QuickSorter 클래스와 아래 컴포넌트를 각각 파일로 저장한다.

~~~csharp
using UnityEngine;
using UnityEngine.UI;
public class QuickSortPanel : MonoBehaviour {
    [SerializeField] InputField input;
    [SerializeField] Text output;
    public void SortText() {
        var fields=input.text.Split(',');
        int[] values=new int[fields.Length];
        for(int i=0;i<fields.Length;i++) {
            if(!int.TryParse(fields[i].Trim(),out values[i])) {
                output.text="Invalid number";return;
            }
        }
        QuickSorter.Sort(values,0,values.Length-1);
        output.text=string.Join(", ",values);
    }
}
~~~

### 실행 영상
<video width="70%" height="70%" controls="controls">
  <source src="/assets/images/post/Algorithm/Sort/QuickSort_004.mp4" type="video/mp4">
</video>

<br>
<br>

<video width="70%" height="70%" controls="controls">
  <source src="/assets/images/post/Algorithm/Sort/QuickSort_005.mp4" type="video/mp4">
</video>
<br>


